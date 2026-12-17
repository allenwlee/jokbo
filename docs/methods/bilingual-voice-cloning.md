# Bilingual Voice Cloning for Genealogy & History Videos

Short, 10–30 second "zero-shot" voice clones often stumble when an English narration switches smoothly into Korean names or historical terms — flattening vowels, hesitating at script boundaries, or drifting in accent. If you have roughly **60 minutes** of clean solo speech from the narrator (for example, prior podcast episodes or voice recordings), you can train a permanent custom voice on a single cloud GPU (such as Google Colab L4 or A100).

The reusable scripts and notebooks under [`voice-clone/`](../../voice-clone/) let you compare **two complementary approaches** using the exact same dataset archive.

## Plain-English Comparison: Which Approach Wins?

| Approach | Notebook | How it works | Strengths | Weakness |
|---|---|---|---|---|
| **Fine-tuned multilingual TTS** (`Qwen3-TTS-12Hz-1.7B-Base`) | `01_train_qwen3_tts_colab.ipynb` | Generates speech directly from English, Korean, or mixed text using a learned custom speaker ID. | Self-contained; no separate commercial TTS step needed per line; preserves natural cadence. | If your training clips are almost all English, aggressive fine-tuning can pull Korean pronunciation toward an English accent. |
| **Voice conversion over a native bilingual TTS** (RVC v2 via Applio) | `02_train_rvc_v2_colab.ipynb` | First synthesize narration with a strong bilingual TTS voice (such as OpenAI `gpt-4o-mini-tts` `cedar`), then convert **only the vocal timbre** into your voice. | Keeps crisp, native Korean pronunciation and timing from the source TTS; produces a small (`~55 MB`) checkpoint that runs fast locally. | Requires picking a source TTS voice close to the narrator's natural pitch and tuning `index_rate` / `protect` to avoid softening Korean consonants. |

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
- **Pick one reference clip (`ref.flac`):** selects the highest-SNR `8.0–10.5 s` clip from the preferred recording tag. Upstream `Qwen3-TTS` recommends using the same `ref_audio` across all training rows for speaker stability.
- **Bundle optional test clips:** any WAVs in `--test-audio-dir` (for example, source TTS clips) are stored under `test_source/` inside the ZIP for side-by-side A/B listening.

### How Much Korean Audio Do You Need?
- **For RVC v2:** Mostly-English data works well because `contentvec` extracts language-agnostic phonetic features from the source TTS voice. If Korean tense consonants (`ㄲ/ㄸ/ㅃ/ㅆ/ㅉ`) or vowels (`ㅓ/ㅡ`) sound slightly softened, lower `INDEX_RATE` (e.g., `0.45` → `0.15–0.25`) and raise `PROTECT` (`0.35` → `0.45`).
- **For Qwen3-TTS:** A 95%-English dataset with only scattered romanized Korean proper nouns relies on cross-lingual transfer from pretraining — and automatic transcription usually writes those terms in Latin letters rather than Hangul. Keep an earlier checkpoint (epoch 4) alongside the final epoch (epoch 8). If Korean still sounds accented, record **5–10 minutes** of pure Korean and mixed-script sentences on the same microphone, pair them with **exact Hangul** transcripts, and re-train.

## Step 2: Run the Colab Notebooks

Upload `voice_dataset_flac.zip` and both notebooks into a Google Drive folder (default: `My Drive/voice-clone`), then open each notebook in Google Colab and choose an **L4** (`24 GB`, BF16) or **A100** (`40 GB+`, BF16) GPU.

> **L4 vs. A100 quality:** Both GPUs use native **BF16** (`bfloat16`) math, so audio quality is the same — only training speed (~2× slower on L4) and batch size change. On `Qwen3-TTS`, the notebook automatically selects `BATCH_SIZE = 2` (effective batch `8`) on L4 versus `4` (`16`) on A100, which means L4 performs twice as many optimizer steps per epoch (epoch 4 on L4 roughly matches epoch 8 on A100). If L4 hits out-of-memory, drop `BATCH_SIZE` to `1`. Do not use a **T4** for `Qwen3-TTS` (it lacks native BF16); T4 works for RVC v2.

## Practical Colab & Upstream Gotchas (Already Handled in the Notebooks)

1. **`Qwen3-TTS` `sft_12hz.py` hardcodes `flash_attention_2`:** The notebook patches it to PyTorch `sdpa` to avoid a ~20-minute `flash-attn` compilation on Colab.
2. **`Qwen3-TTS` `sft_12hz.py` copies `MODEL_PATH` with `shutil.copytree`:** Passing a Hugging Face repo ID directly fails at checkpoint export. The notebook downloads `Qwen/Qwen3-TTS-12Hz-1.7B-Base` to `/content/base_model` via `snapshot_download` first.
3. **Checkpoint disk space:** Each saved `Qwen3-TTS` epoch writes a full copy of the model (`~3.5–4.5 GB`). The notebook patches the save guard to keep only **epoch 4** (`checkpoint-epoch-3`) and the **final epoch** (`checkpoint-epoch-7`), and checks free Drive space before copying.
4. **Audio transcription on Python 3.13 / CUDA 13:** `faster-whisper` can fail on newer Colab images due to `PyAV` removing `metadata_errors` from `av.open()` and `ctranslate2` requiring CUDA 12's `libcublas.so.12`. Notebook 1 uses `openai-whisper` (`large-v3`, `verbose=None`) directly on Colab's preinstalled PyTorch CUDA and caches `train_raw.jsonl` back to Drive so re-runs skip transcription.
5. **Applio dependency isolation and CLI flags:** Notebook 2 installs `IAHispano/Applio`'s headless `requirements-engine.txt` into an isolated `uv` Python 3.12 virtual environment (matching Applio's official headless Colab pattern) and uses hyphenated `click` flags (`--model-name`, `--total-epoch`, `--sample-rate`, `--save-every-epoch`).
6. **Avoid `os.walk` over Google Drive FUSE:** Recursively walking a large `MyDrive` through Colab's FUSE mount can hang for minutes. Both notebooks check direct paths first, then stop on the first match via shallow breadth-first search (`collections.deque`, `follow_symlinks=True`).
7. **Shared Drive folders in Colab:**
   - Colab's `drive.mount` only exposes **My Drive** and **Shared drives** — not **Shared with me**. If you open a shared folder from another account, click **Organize → Add shortcut** into **My Drive** first.
   - Colab disables **Runtime → Run all** on notebooks shared with multiple writers. Click **File → Save a copy in Drive** once to make a private copy before running all cells unattended.
