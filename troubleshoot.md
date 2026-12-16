# Troubleshooting — Documentary Studio

Every problem hit while building, assembling, or verifying **Documentary Studio**, with root cause and exact fix.

---

## 1. Setup & environment
### 1.1 HyperFrames prints "Not signed in to HeyGen"
- **Problem:** Running `npx hyperframes auth status` reports `Not signed in to HeyGen`, causing confusion over whether local rendering is blocked.
- **Cause:** HeyGen sign-in is only required for HyperFrames Cloud / Pro stock or template features, **not** local Chromium HTML-to-MP4 rendering.
- **Fix:** Set telemetry/update opt-outs and run `npx --no-install hyperframes render <dir> --output out.mp4` directly (automated by `scripts/render_plates.py`).

### 1.2 Pillow bitmap fallback text in Linux containers / CI
- **Problem:** Pillow renders tiny unreadable fallback text when `"arialbd.ttf"` or `"arial.ttf"` is absent on Ubuntu runners.
- **Cause:** Windows TrueType fonts are not shipped by default on Linux.
- **Fix:** `scripts/render_plates.py` checks cross-platform font candidates (`arialbd.ttf`, `DejaVuSans-Bold.ttf`, `/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf`, `LiberationSans-Bold.ttf`, `/System/Library/Fonts/Helvetica.ttc`). Install `fonts-dejavu-core` on Debian/Ubuntu CI runners.

## 2. Dependencies
### 2.1 `faster-whisper` crashes in `decode_audio` with `TypeError: open() got an unexpected keyword argument 'metadata_errors'`
- **Problem:** Passing a file path string directly to `WhisperModel.transcribe(str(vo_wav))` throws `TypeError` inside `faster_whisper/audio.py` -> `av.open(..., metadata_errors="ignore")`.
- **Cause:** Mismatch between installed `faster-whisper` and `PyAV` (`av`) container API.
- **Fix:** `scripts/voice_and_sync.py` decodes `vo.wav` with `ffmpeg -ar 16000 -ac 1 -f s16le pipe:1` into a `float32` NumPy array (`load_audio_16k_float32`) and passes the array straight to `model.transcribe()`, bypassing `PyAV` completely.

### 2.2 Offline or headless environments without Whisper model cache
- **Problem:** First run of `faster-whisper` attempts to download `small.en` from Hugging Face Hub, which fails in offline CI containers.
- **Cause:** Whisper weights are cached remotely by default.
- **Fix:** Pass `--skip-whisper` to `scripts/voice_and_sync.py` for proportional beat alignment without model downloads.

## 3. Script & encoding
### 3.1 `JSONDecodeError: Unexpected UTF-8 BOM` or `\ufeff` leaking into Markdown
- **Problem:** Files edited or written with Windows PowerShell `Set-Content -Encoding UTF8` trigger `Unexpected UTF-8 BOM (decode using utf-8-sig)` or prepend an invisible `\ufeff` to the first chapter/caption.
- **Cause:** Windows PowerShell 5.1 writes a UTF-8 Byte Order Mark (`0xEF 0xBB 0xBF`) on UTF-8 files.
- **Fix:** `common.load_json`, `validate_script.py`, and `voice_and_sync.py` read files using `encoding="utf-8-sig"`, and `assemble.py` strips any stray `\ufeff` before building `publish-<slug>.md`.

## 4. Media & audio pipeline
### 4.1 Earshot warns `"the pick is a guess: earshot makes no ..."`
- **Problem:** Poetic SFX descriptions (e.g. `"unrolling a large parchment map"`) trigger guesswork fallbacks or unexpected sounds like `bongo/low`.
- **Cause:** Earshot's 922-design catalog maps concrete physical nouns and actions (`page/turn`, `clock/mechanical`, `pen/ballpoint`, `switch/small`, `drawer`, `shutter`) rather than poetic textures.
- **Fix:** Use plain physical sound nouns in `styles/presets.json` (`"turning a book page"`, `"a wooden clock ticking"`, `"a pen click"`).

### 4.2 HyperFrames duration rounding causes minor A/V drift
- **Problem:** Passing 2-decimal HTML `data-duration` (`%.2f`) across multi-shot timelines dropped 1–2 frames (`av_drift_sec` creeping up).
- **Cause:** Frame durations at `30 fps` need higher precision than `0.01s`.
- **Fix:** `init_project.py` emits `__DURATION__` with `4` decimal places (`f"{duration:.4f}"`).

## 5. QA & verification
### 5.1 Custom resolutions or rough cuts fail hardcoded QA bounds
- **Problem:** Dry-run/low-res smoke checks or quiet ambient films fail when resolution or LUFS checks hardcode `1920x1080` or `-14.0 LUFS`.
- **Cause:** Static assertions block legitimate non-default exports.
- **Fix:** Set env overrides before running `qa_verify.py`:
  `EXPECTED_SIZE=1280x720 DOC_MAX_AV_DRIFT=0.5 DOC_LUFS_MIN=-18 DOC_LUFS_MAX=-10 python scripts/qa_verify.py <project>`.

## 6. Publishing & repo
### 6.1 Multi-account `gh` CLI confusion
- **Problem:** Pushing or creating repos fails with permission errors if another GitHub account is active in `gh`.
- **Cause:** Multiple authenticated accounts exist in the keyring.
- **Fix:** Run `gh auth status` to verify the active account (`phuchungbhutia`) and switch with `gh auth switch -u phuchungbhutia` if needed. Remember PowerShell treats `git`/`gh` stderr progress messages as native errors — inspect command output text rather than `$LASTEXITCODE` alone.

---
*Last updated 2026-12-16 alongside initial v1.0.0 release. Add an entry whenever a problem costs more than 15 minutes to diagnose.*
