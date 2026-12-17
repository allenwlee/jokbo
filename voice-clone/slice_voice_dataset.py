#!/usr/bin/env python3
"""Slice solo spoken-word recordings into a clean FLAC dataset for voice cloning.

Trims optional intro/outro spans, applies a 70 Hz high-pass filter and EBU R128
loudness normalization (-18 LUFS), splits on natural pauses detected by ffmpeg,
rejects clips with elevated background noise floors (such as music beds), picks
the cleanest reference clip from the preferred source tag, and packages the
result into a ZIP archive.

Example:
    python3 slice_voice_dataset.py \\
        --input ep01:raw/episode01.mp3:120:1800 \\
        --input ep02:raw/episode02.mp3:100:2000 \\
        --out-dir work/voice_dataset.local \\
        --zip-name voice_dataset_flac.zip \\
        --target-minutes 60
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import tempfile
import zipfile
from datetime import datetime, timedelta, timezone

import numpy as np
from scipy.io import wavfile

JST = timezone(timedelta(hours=9))
SILENCE_RE = re.compile(r"silence_start:\s*([0-9.]+).*?silence_end:\s*([0-9.]+)", re.S)


def parse_input_spec(spec: str) -> tuple[str, str, float, float | None]:
    parts = spec.rsplit(":", 3)
    if len(parts) < 2:
        raise argparse.ArgumentTypeError(
            f"Invalid --input {spec!r}; expected TAG:PATH or TAG:PATH:START_SEC[:END_SEC]"
        )
    if len(parts) == 2:
        tag, path = parts
        return tag, path, 0.0, None
    if len(parts) == 3:
        tag, path, start_s = parts
        return tag, path, float(start_s), None
    tag, path, start_s, end_s = parts
    return tag, path, float(start_s), (float(end_s) if end_s else None)


def slice_dataset(args: argparse.Namespace) -> None:
    clips_dir = os.path.join(args.out_dir, "clips_flac")
    os.makedirs(clips_dir, exist_ok=True)
    target_sec = args.target_minutes * 60.0

    manifest: list[dict] = []
    total_sec = 0.0
    rejected_noise = 0
    by_tag: dict[str, list[dict]] = {}

    with tempfile.TemporaryDirectory(prefix="voice_slice_") as tmpdir:
        chunk_wav = os.path.join(tmpdir, "chunk.wav")
        for tag, src_path, t_start, t_end in args.inputs:
            if total_sec >= target_sec:
                break
            if not os.path.isfile(src_path):
                raise FileNotFoundError(f"Input audio not found: {src_path}")

            clean_wav = os.path.join(tmpdir, f"{tag}_clean.wav")
            cmd = ["ffmpeg", "-y", "-v", "error"]
            if t_start > 0:
                cmd += ["-ss", str(t_start)]
            if t_end is not None:
                cmd += ["-to", str(t_end)]
            cmd += [
                "-i",
                src_path,
                "-ac",
                "1",
                "-ar",
                str(args.sample_rate),
                "-af",
                f"highpass=f={args.highpass_hz},loudnorm=I={args.lufs}:TP=-1.5:LRA=11",
                clean_wav,
            ]
            subprocess.run(cmd, check=True)

            det = subprocess.run(
                [
                    "ffmpeg",
                    "-i",
                    clean_wav,
                    "-af",
                    f"silencedetect=noise={args.silence_db}dB:d={args.silence_sec}",
                    "-f",
                    "null",
                    "-",
                ],
                capture_output=True,
                text=True,
                check=False,
            ).stderr
            silences = [(float(a), float(b)) for a, b in SILENCE_RE.findall(det)]

            sr, data = wavfile.read(clean_wav)
            if data.ndim > 1:
                data = data.mean(axis=1)
            xf = data.astype(np.float32) / 32768.0
            dur = len(xf) / sr

            cuts = (
                [0.0]
                + [(a + b) / 2.0 for a, b in silences if 0.5 < (a + b) / 2.0 < dur - 0.5]
                + [dur]
            )

            win = int(round(sr * 0.025))
            hop = int(round(sr * 0.010))
            idx = 0
            i = 0
            ep_kept = 0
            ep_sec = 0.0

            while i < len(cuts) - 1 and total_sec < target_sec:
                seg_s = cuts[i]
                j = i + 1
                while j < len(cuts) - 1 and (cuts[j + 1] - seg_s) <= args.max_dur:
                    j += 1
                seg_e = cuts[j]
                if args.min_dur <= (seg_e - seg_s) <= args.max_dur:
                    a_i = max(0, int((seg_s - args.pad_sec) * sr))
                    b_i = min(len(xf), int((seg_e + args.pad_sec) * sr))
                    chunk = xf[a_i:b_i]
                    nf = (len(chunk) - win) // hop
                    if nf > 20:
                        frames = np.lib.stride_tricks.as_strided(
                            chunk, shape=(nf, win), strides=(hop * 4, 4)
                        )
                        rdb = 20.0 * np.log10(np.sqrt((frames ** 2).mean(axis=1) + 1e-12))
                        floor_db = float(np.percentile(rdb, 10))
                        speech_db = float(np.percentile(rdb, 90))
                        snr_db = speech_db - floor_db
                        if floor_db > args.max_floor_db or snr_db < args.min_snr_db:
                            rejected_noise += 1
                        else:
                            idx += 1
                            cdur = len(chunk) / sr
                            fname = f"{tag}_{idx:04d}.flac"
                            out_flac = os.path.join(clips_dir, fname)
                            pcm = np.clip(chunk * 32767.0, -32768, 32767).astype(np.int16)
                            wavfile.write(chunk_wav, sr, pcm)
                            subprocess.run(
                                ["ffmpeg", "-y", "-v", "error", "-i", chunk_wav, "-c:a", "flac", out_flac],
                                check=True,
                            )
                            rec = {
                                "file": fname,
                                "episode": tag,
                                "dur": round(cdur, 3),
                                "snr_db": round(snr_db, 1),
                                "floor_db": round(floor_db, 1),
                            }
                            manifest.append(rec)
                            by_tag.setdefault(tag, []).append(rec)
                            ep_kept += 1
                            ep_sec += cdur
                            total_sec += cdur
                i = j

            os.remove(clean_wav)
            print(f"{tag}: kept {ep_kept} clips ({ep_sec / 60:.1f} min)")

    if not manifest:
        raise RuntimeError("No clips passed the duration and noise-floor filters.")

    ref_tag = args.ref_tag or args.inputs[0][0]
    ref_pool = [m for m in manifest if m["episode"] == ref_tag and 8.0 <= m["dur"] <= 10.5]
    if not ref_pool:
        ref_pool = [m for m in manifest if 6.0 <= m["dur"] <= 11.5] or manifest
    ref_pick = max(ref_pool, key=lambda m: m["snr_db"])

    ref_dst = os.path.join(args.out_dir, "ref.flac")
    shutil.copy2(os.path.join(clips_dir, ref_pick["file"]), ref_dst)

    manifest_obj = {
        "created_jst": datetime.now(JST).strftime("%Y-%m-%d %H:%M:%S+09:00"),
        "total_clips": len(manifest),
        "total_min": round(total_sec / 60.0, 2),
        "rejected_music_noise": rejected_noise,
        "ref_clip": ref_pick,
        "audio_spec": {
            "format": "flac",
            "sample_rate_hz": args.sample_rate,
            "channels": 1,
            "highpass_hz": args.highpass_hz,
            "loudnorm": f"I={args.lufs}:TP=-1.5:LRA=11",
        },
        "episodes": {
            tag: {"clips": len(arr), "minutes": round(sum(x["dur"] for x in arr) / 60.0, 2)}
            for tag, arr in by_tag.items()
        },
        "clips": manifest,
    }
    manifest_path = os.path.join(args.out_dir, "clips_manifest.json")
    with open(manifest_path, "w", encoding="utf-8") as f:
        json.dump(manifest_obj, f, indent=2, ensure_ascii=False)

    zip_path = os.path.join(args.out_dir, args.zip_name)
    with zipfile.ZipFile(zip_path, "w") as zf:
        for rec in manifest:
            fn = rec["file"]
            zf.write(os.path.join(clips_dir, fn), arcname=f"clips/{fn}", compress_type=zipfile.ZIP_STORED)
        zf.write(ref_dst, arcname="ref.flac", compress_type=zipfile.ZIP_STORED)
        zf.write(manifest_path, arcname="clips_manifest.json", compress_type=zipfile.ZIP_DEFLATED)
        if args.test_audio_dir and os.path.isdir(args.test_audio_dir):
            for fn in sorted(os.listdir(args.test_audio_dir)):
                if fn.lower().endswith((".wav", ".flac", ".mp3")):
                    zf.write(
                        os.path.join(args.test_audio_dir, fn),
                        arcname=f"test_source/{fn}",
                        compress_type=zipfile.ZIP_DEFLATED,
                    )

    with zipfile.ZipFile(zip_path, "r") as zf:
        bad = zf.testzip()
        if bad is not None:
            raise RuntimeError(f"Corrupt ZIP member: {bad}")
        entry_count = len(zf.namelist())

    print(
        f"TOTAL: {len(manifest)} clips, {total_sec / 60:.2f} min | "
        f"rejected={rejected_noise} | ref={ref_pick['file']} ({ref_pick['snr_db']} dB SNR)"
    )
    print(f"Wrote {zip_path} ({os.path.getsize(zip_path) / (1024 ** 2):.1f} MB, {entry_count} entries)")


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument(
        "--input",
        dest="inputs",
        action="append",
        required=True,
        type=parse_input_spec,
        help="Source audio as TAG:PATH or TAG:PATH:START_SEC[:END_SEC]. Repeatable.",
    )
    p.add_argument("--out-dir", required=True, help="Output directory (use a git-ignored *.local* path).")
    p.add_argument("--zip-name", default="voice_dataset_flac.zip", help="Output ZIP filename.")
    p.add_argument("--target-minutes", type=float, default=60.0, help="Stop once this many minutes are kept.")
    p.add_argument("--min-dur", type=float, default=4.0, help="Minimum grouped segment length (seconds).")
    p.add_argument("--max-dur", type=float, default=11.5, help="Maximum grouped segment length (seconds).")
    p.add_argument("--pad-sec", type=float, default=0.14, help="Padding kept on each side of a cut (seconds).")
    p.add_argument("--sample-rate", type=int, default=44100, help="Output FLAC sample rate (Hz).")
    p.add_argument("--highpass-hz", type=int, default=70, help="High-pass cutoff (Hz) to trim low rumble.")
    p.add_argument("--lufs", type=float, default=-18.0, help="Target integrated loudness (LUFS).")
    p.add_argument("--silence-db", type=float, default=-42.0, help="ffmpeg silencedetect noise threshold (dB).")
    p.add_argument("--silence-sec", type=float, default=0.35, help="Minimum pause duration for splitting (s).")
    p.add_argument("--max-floor-db", type=float, default=-44.0, help="Reject clips with 10th-pct RMS above this.")
    p.add_argument("--min-snr-db", type=float, default=32.0, help="Reject clips with 90th-10th pct below this.")
    p.add_argument("--ref-tag", default=None, help="Preferred episode tag for choosing ref.flac.")
    p.add_argument("--test-audio-dir", default=None, help="Optional folder of source clips to bundle as test_source/.")
    slice_dataset(p.parse_args())


if __name__ == "__main__":
    main()
