# Changelog

All notable changes to **Documentary Studio** will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]
### Fixed
- Raised Pillow fallback card bottom margin (`pad_bottom = 0.23 * height`) in `scripts/render_plates.py` so burned captions never overlap the lower card border.

## [1.0.0] - 2026-12-16
### Added
- `SKILL.md` end-to-end documentary workflow combining AI story/prompt guides with Python + FFmpeg mastering.
- `references/story-and-script-prompt.md` with Short (30s–90s) and Detailed (2–15m) kid-friendly, simple-English, TTS-ready prompts and hook pitch prompt.
- `references/styles.md` and `styles/presets.json` with 14 separate visual style presets (`crime-story`, `explainer`, `2d`, `3d`, `animated`, `science`, `paper`, `dossier`, `inkwash`, `atlas`, `maps`, `finance`, `historical`, `mystery`).
- `references/external-generators.md` for Google Flow / Veo and Nano Banana integration via hybrid `shots.json`.
- `references/publish-pack.md` and `assemble.py` support for multi-platform `publish-<slug>.md` (YouTube, Facebook, Instagram titles, descriptions, captions, hashtags, tags, chapters, credits).
- Portable Python CLI pipeline (`doctor.py`, `init_project.py`, `validate_script.py`, `voice_and_sync.py`, `sound_and_sfx.py`, `render_plates.py`, `assemble.py`, `qa_verify.py`) and HyperFrames GSAP HTML template (`templates/hyperframes-scene/`).
- Repository hygiene: `requirements.txt`, `LICENSE` (MIT), `.gitignore`, `README.md`, `troubleshoot.md`, and `.github/workflows/lint.yml`.

### Fixed
- Decoded `vo.wav` via `ffmpeg` to a `16 kHz` `float32` NumPy array before calling `faster-whisper` so `PyAV` `metadata_errors` crashes are avoided.
- Added `utf-8-sig` reading and `.lstrip("\ufeff")` sanitization so Windows PowerShell BOM markers never leak into JSON parsing or `publish-*.md`.
- Parameterized `EXPECTED_SIZE`, `DOC_MAX_AV_DRIFT`, `DOC_LUFS_MIN`, and `DOC_LUFS_MAX` in `qa_verify.py` and added cross-platform Linux/macOS font fallbacks in `render_plates.py`.
- Tuned `atlas` Earshot prompts to concrete catalog nouns (`turning a book page`, `a wooden clock ticking`, `a pen click`) and refined `render_plates.py` duration formatting to `.4f`.
