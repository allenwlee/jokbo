# Bilingual Voice Cloning for Genealogy & History Videos

Short, 10–30 second "zero-shot" voice clones often stumble when an English narration switches smoothly into Korean names or historical terms — flattening vowels, hesitating at script boundaries, or drifting in accent. If you have roughly **60 minutes** of clean solo speech from the narrator (for example, prior podcast episodes or voice recordings), you can train a permanent custom voice on a single cloud GPU (such as Google Colab L4 or A100).

The reusable scripts and notebooks under [`voice-clone/`](../../voice-clone/) let you compare **two complementary approaches** using the exact same dataset archive.

## Plain-English Comparison: Which Approach Wins?

| Approach | Notebook | How it works | Strengths | Weakness |
|---|---|---|---|---|
| **Fine-tuned multilingual TTS** (`Qwen3-TTS-12Hz-1.7B-Base`) | `01_train_qwen3_tts_colab.ipynb` (first run) & `01_train_qwen3_tts_v2_colab.ipynb` (fast cleaned re-train) | Generates speech directly from English, Korean, or mixed text using a learned custom speaker ID. | Self-contained; strongest vocal likeness in our A/B tests; preserves natural cadence once trained on complete sentences with a falling-pitch reference clip (`LR = 3e-6`, `language="Auto"`, `temperature=0.30`). | Sensitive to reference-clip pitch contour and cut-off sentences. Aggressive fine-tuning (`5e-6`+) or a rising/mid-sentence `ref` clip bakes high pitch, phrase-final upturns, and accent drift into the voice. |
| **Voice conversion over a native bilingual TTS** (RVC v2 via Applio) | `02_train_rvc_v2_colab.ipynb` | First synthesize narration with a strong bilingual TTS voice (such as OpenAI `gpt-4o-mini-tts` `cedar`), then convert **only the vocal timbre** into your voice. | Keeps crisp, native Korean pronunciation and timing from the source TTS; produces a small (`~55 MB`) checkpoint (`+ ~546 MB` index) that runs fast locally. | Lower vocal likeness than a well-tuned `Qwen3-TTS` run in our tests; requires a source TTS voice within `±1` semitone and slower training (`~49 min` on A100 for 100 epochs / 60 min without GPU caching). |

**Pitch-matching tip for RVC v2:** Measure the median fundamental frequency (`F0`) of the source TTS voice and the target narrator's recordings. Compute the shift in semitones with `12 * log2(target_hz / source_hz)`. Choosing a source voice within `±1` semitone produces noticeably more natural results than large pitch shifts.

## Step 1: Prepare a Clean 60-Minute Dataset

Use [`voice-clone/slice_voice_dataset.py`](../../voice-clone/slice_voice_dataset.py) to convert raw mono/stereo solo recordings into a lossless FLAC ZIP archive (`~110–130 MB` for 60 minutes):

```bash
python3 voice-clone/slice_voice_dataset.py \
  --input ep01:work/raw.local/recording_01.mp3:120:1800 \
  --input ep02:work/raw.local/recording_02.mp3:100:2000 \
  --out-dir work/voice_dataset.local \
  --zip-name voice_dataset_flac.zip \
  --target-minutes 60 \
  --test-audio-dir work/test_source.local
```

What the script does:
- **Keep one consistent era and microphone.** Mixing recordings separated by many years or different delivery energy shifts median pitch (`F0`) and introduces wobble even when vocal timbre is unchanged. Skip unmastered or heavily compressed drafts.
- **Trim intro/outro music** via `START_SEC:END_SEC` per file.
- **Normalize and filter:** mono `44.1 kHz`, `70 Hz` high-pass filter (removes low microphone rumble), EBU R128 loudness normalization (`-18 LUFS`, true peak `-1.5 dBTP`).
- **Split on natural pauses:** groups consecutive utterances between `silencedetect` midpoints (`-42 dB`, `>= 0.35 s`) into `4.0–11.5 s` clips with `0.14 s` padding (skipping any uninterrupted span longer than `11.5 s` rather than cutting mid-word).
- **Reject music beds automatically:** drops any clip whose 10th-percentile 25 ms RMS floor exceeds `-44 dBFS` or whose 90th-minus-10th percentile SNR is below `32 dB`.
- **Pick one initial reference clip (`ref.flac`):** selects the highest-SNR `8.0–10.5 s` clip from the preferred recording tag. Upstream `Qwen3-TTS` recommends using the same `ref_audio` across all training rows for speaker stability. **Important:** `slice_voice_dataset.py` optimizes SNR only — before relying on `ref.flac` for `Qwen3-TTS`, verify its transcript is a complete declarative sentence and inspect its **final `0.5–1.0 s` voiced pitch window** (see Step 2).
- **Bundle optional test clips:** any WAVs in `--test-audio-dir` (for example, source TTS clips) are stored under `test_source/` inside the ZIP for side-by-side A/B listening.

### How Much Korean Audio Do You Need?
- **For RVC v2:** Mostly-English data works well because `contentvec` extracts language-agnostic phonetic features from the source TTS voice. If Korean tense consonants (`ㄲ/ㄸ/ㅃ/ㅆ/ㅉ`) or vowels (`ㅓ/ㅡ`) sound slightly softened, lower `INDEX_RATE` (e.g., `0.45` → `0.15–0.25`) and raise `PROTECT` (`0.35` → `0.45`).
- **For Qwen3-TTS:** Even a ~99%-English dataset (in our cleaned run, only `2 / 306` kept clips contained Hangul) can produce natural mixed EN+KO narration **if** you avoid overwriting the base model's multilingual prior: keep `LR = 3e-6`, write Korean terms in **inline Hangul** (not romanization — `language="English"` reads romanized `eo` literally rather than as *uh*), and synthesize mixed lines with **`language="Auto"`** at `temperature = 0.30`. Save an intermediate checkpoint (e.g., epoch 6 alongside epoch 8 on A100) so you have a tighter-pitch, slower-paced fallback if the final epoch dips low on a line. If Korean still sounds accented, record **5–10 minutes** of pure Korean and mixed-script sentences on the same microphone with **exact Hangul** transcripts and re-train.

## Step 2: Clean Transcripts & Check Reference-Clip Pitch (Before Final Qwen3-TTS)

Pause-based slicing splits cleanly between breaths, not necessarily between grammatical sentences. After your first pass of `01_train_qwen3_tts_colab.ipynb` writes `train_raw.jsonl` to Drive, a 5-minute cleanup before running `01_train_qwen3_tts_v2_colab.ipynb` made the difference between a rejected voice and our winning voice:

1. **Drop incomplete utterances:** remove rows whose transcript lacks terminal punctuation (`.`, `!`, `?`), ends in `...`, starts with a lowercase letter, or ends in `?` (questions add rising inflection). Fix recurring Whisper typos on domain or Korean terms. *(In our run, this dropped `91 / 397` clips — `62` without terminal punctuation, `18` trailing ellipses, `10` lowercase starts, `1` question — leaving `306` complete sentences / `46.29 min`.)*
2. **Inspect the reference clip's final `0.5–1.0 s` pitch, not just SNR or coarse thirds:** SNR alone can pick a clip that stops mid-clause on a comma with an upward pitch spike, which `Qwen3-TTS` copies onto every synthesized sentence. Coarse first/middle/last-third pitch averages can hide a late spike on the final word. Even a complete sentence can end slightly upward: in our dataset, the auto-picked `58.8 dB` SNR clip rose `+24.9 Hz` in its final `0.5 s` (and a `64.7 dB` complete sentence still rose `+10.5 Hz`), while a `48.5 dB` complete declarative sentence fell `-26.1 Hz` smoothly in its final `0.3 s` and eliminated rising phrase-final upturns.
3. **Re-train fast with `01_train_qwen3_tts_v2_colab.ipynb`:** upload `train_raw_v2.jsonl`, set `REF_STEM` in Cell 2, and run on A100 (`~4.3 min` of SFT for 306 clips at `LR = 3e-6`, `batch_size = 4`, effective `16`, `8` epochs). The notebook compares pure English, mixed EN+Hangul (`English` vs. `Auto`), and pure Korean across three checkpoints (`ep4`, `ep6`, `ep8` on A100; `ep2`, `ep4`, `ep6` on L4).
4. **Pair ASR checks with human listening:** automated transcribe-back catches dropped words quickly, but can still mishear rare historical Korean titles (the same misrecognition occurred on both `cedar` and `Qwen3-TTS` in our pure-Korean test). Always pick the winning checkpoint by ear.

## Step 3: Run the Colab Notebooks

Upload `voice_dataset_flac.zip` and the notebooks into a Google Drive folder (default: `My Drive/voice-clone`), then open each notebook in Google Colab and choose an **L4** (`24 GB`, BF16) or **A100** (`40 GB+`, BF16) GPU.

> **L4 vs. A100 quality & measured runtimes:** Both GPUs use native **BF16** (`bfloat16`) math, so audio quality is the same — only speed and batch size change. On `Qwen3-TTS`, the notebooks select `BATCH_SIZE = 2` (effective batch `8`) on L4 versus `4` (`16`) on A100 (`v1` SFT on 397 clips took `11.51 min` on L4; `v2` SFT on 306 clips took `4.26 min` on A100, excluding setup/Drive copy). On L4, `BATCH_SIZE = 2` takes twice as many optimizer steps per epoch, so `01_train_qwen3_tts_v2_colab.ipynb` reduces `NUM_EPOCHS` to `6` (saving `ep2/ep4/ep6`). If L4 hits out-of-memory, drop `BATCH_SIZE` to `1`. Do not use a **T4** for `Qwen3-TTS` (it lacks native BF16); T4 works for RVC v2. On `RVC v2`, 100 epochs on ~60 min of audio took `49.43 min` on A100 (`~29 s/epoch`, `batch_size = 16`) without GPU dataset caching.

## Practical Colab & Upstream Gotchas (Already Handled in the Notebooks)

1. **`Qwen3-TTS` `sft_12hz.py` hardcodes `flash_attention_2`:** The notebooks patch it to PyTorch `sdpa` to avoid a ~20-minute `flash-attn` compilation on Colab.
2. **`Qwen3-TTS` `sft_12hz.py` fails on `accelerate 1.12+` with `log_with="tensorboard"`:** Passing `log_with="tensorboard"` without `logging_dir` raises `ValueError`. Both `Qwen3-TTS` notebooks strip `, log_with="tensorboard"` automatically.
3. **`Qwen3-TTS` `sft_12hz.py` copies `MODEL_PATH` with `shutil.copytree`:** Passing a Hugging Face repo ID directly fails at checkpoint export. The notebooks download `Qwen/Qwen3-TTS-12Hz-1.7B-Base` to `/content/base_model` via `snapshot_download` first, and pass `ignore=shutil.ignore_patterns(".cache")` when copying checkpoints to Drive.
4. **Checkpoint disk space & codec cache:** Each saved `Qwen3-TTS` epoch writes a full copy of the model (`~3.8 GB` `model.safetensors`). The notebooks patch the save guard to keep only selected epochs (`ep4`/`ep8` in v1; `ep4`/`ep6`/`ep8` on A100 or `ep2`/`ep4`/`ep6` on L4 in v2) and check free Drive space before copying. The v2 notebook also caches `train_with_codes_v2.jsonl` (`~3 MB`) back to Drive — set `FORCE_RETOKENIZE = True` if you change `train_raw_v2.jsonl` or `REF_STEM`.
5. **Audio transcription on Python 3.13 / CUDA 13:** `faster-whisper` can fail on newer Colab images due to `PyAV` removing `metadata_errors` from `av.open()` and `ctranslate2` requiring CUDA 12's `libcublas.so.12`. Notebook 1 uses `openai-whisper` (`large-v3`, `verbose=None`) directly on Colab's preinstalled PyTorch CUDA and caches `train_raw.jsonl` back to Drive so re-runs skip transcription.
6. **Applio dependency isolation, silent `MPLBACKEND` crash, and flags:** Notebook 2 installs `IAHispano/Applio`'s headless `requirements-engine.txt` into an isolated `uv` Python 3.12 virtual environment and uses hyphenated `click` flags (`--model-name`, `--total-epoch`, `--sample-rate`, `--save-every-epoch`). Colab exports `MPLBACKEND=module://matplotlib_inline.backend_inline`, which is absent inside the isolated venv and causes `core.py train` to crash at import time (before writing `train.log` or `.pth`) while `core.py` swallows the non-zero exit. Notebook 2 passes `MPLBACKEND=Agg` to every Applio call. Also note `--save-only-latest` retains only the final `.pth` weight even if lowest generator loss occurred earlier (remove it to compare intermediate epochs), and Applio's `--cache-data-in-gpu` option can speed up training on high-VRAM GPUs if desired.
7. **Avoid `os.walk` over Google Drive FUSE:** Recursively walking a large `MyDrive` through Colab's FUSE mount can hang for minutes. All notebooks check direct paths first, then stop on the first match via shallow breadth-first search (`collections.deque`, `follow_symlinks=True`).
8. **Shared Drive folders in Colab:**
   - Colab's `drive.mount` only exposes **My Drive** and **Shared drives** — not **Shared with me**. If you open a shared folder from another account, click **Organize → Add shortcut** into **My Drive** first.
   - Colab disables **Runtime → Run all** on notebooks shared with multiple writers. Click **File → Save a copy in Drive** once to make a private copy before running all cells unattended.
