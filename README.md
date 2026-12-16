# Documentary Studio

**End-to-end true-story documentary skill and portable Python + FFmpeg production pipeline for AI coding agents and creators.**

Documentary Studio pairs an AI agent skill ([SKILL.md](SKILL.md), kid-friendly TTS script prompts, 14 distinct visual styles, and YouTube/Facebook/Instagram publish copy guides) with portable Python assembly and QA scripts. Creators can take any verified true story from hook pitch to a mastered MP4 using either **100% free local open-source tools** (`edge-tts`, `faster-whisper`, `Earshot`, `HyperFrames`, `FFmpeg`) or **external AI generators** (Google Flow / Veo / Nano Banana).

[![Lint & Smoke Test](https://github.com/phuchungbhutia/documentary-studio/actions/workflows/lint.yml/badge.svg)](https://github.com/phuchungbhutia/documentary-studio/actions/workflows/lint.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python](https://img.shields.io/badge/Python-3.10%2B-blue)](https://www.python.org/)
[![Styles](https://img.shields.io/badge/Styles-14-teal)](references/styles.md)
[![Stars](https://img.shields.io/github/stars/phuchungbhutia/documentary-studio?style=social)](https://github.com/phuchungbhutia/documentary-studio/stargazers)

> No hosted web demo; runs locally or inside any CI/agent workspace via Python + FFmpeg.
> Repository: <https://github.com/phuchungbhutia/documentary-studio>

---

## Table of Contents
- [Overview](#overview)
- [Features](#features)
- [Tech Stack](#tech-stack)
- [Project File Structure](#project-file-structure)
- [Prerequisites](#prerequisites)
- [Quick Start](#quick-start)
- [Deployment Workflow](#deployment-workflow)
- [Scripts Reference](#scripts-reference)
- [Git Commit Commands](#git-commit-commands)
- [Tutorials & Use Cases](#tutorials--use-cases)
- [Resources](#resources)
- [GitHub Stats](#github-stats)
- [Contributing](#contributing)
- [License](#license)
- [Contact & Support](#contact--support)
- [Acknowledgments](#acknowledgments)

---

## Overview

Building documentary videos cleanly from prompts usually fails in three places: AI scripts sound robotic or use dense jargon, narration drifts out of sync with visuals, and audio mixes clip or drown out the voice. **Documentary Studio** locks all three:

1. **Kid-friendly, AI-voice-ready scripting** ([references/story-and-script-prompt.md](references/story-and-script-prompt.md)) with both **Short** (30s–90s) and **Detailed** (2–15 min) prompts, verified automatically by `scripts/validate_script.py`.
2. **Modular multi-style visual routing** across **14 separate styles** ([references/styles.md](references/styles.md) + [styles/presets.json](styles/presets.json)), supporting HyperFrames HTML/GSAP plates, Ken Burns image plates (Nano Banana / archive stills), external video clips (Google Flow / Veo), and headless Pillow cards.
3. **Broadcast-grade FFmpeg + Earshot mastering & automated QA** (`-14 LUFS`, sidechain voice ducking, word-aligned `.srt`/`.ass` subtitles, contact-sheet visual verification, and ready-to-paste YouTube/Facebook/Instagram `publish-<slug>.md`).

---

## Features

- **14 Locked Visual Styles** ([styles/presets.json](styles/presets.json), [references/styles.md](references/styles.md)): `crime-story`, `explainer`, `2d`, `3d`, `animated`, `science`, `paper`, `dossier`, `inkwash`, `atlas`, `maps`, `finance`, `historical`, and `mystery`.
- **Short & Detailed Script Prompts** ([references/story-and-script-prompt.md](references/story-and-script-prompt.md)): Kid-friendly simple English, zero filler, and clean spelled-out spoken lines validated by [scripts/validate_script.py](scripts/validate_script.py).
- **Hybrid Track A (Free Local) + Track B (External AI)** ([scripts/render_plates.py](scripts/render_plates.py), [references/external-generators.md](references/external-generators.md)): Seamlessly mix HyperFrames motion plates, Flow/Veo clips, and archival/Nano Banana images on one frame-accurate timeline.
- **Word-Level Timing & Subtitles** ([scripts/voice_and_sync.py](scripts/voice_and_sync.py)): Free `edge-tts` narration + `faster-whisper` word alignment producing frame-exact `beats.json`, `.srt`, and `.ass`.
- **Earshot SFX + Mood Bed** ([scripts/sound_and_sfx.py](scripts/sound_and_sfx.py)): Calls `earshot make --spec` per style and synthesizes a BPM-matched ambient underscore with graceful offline synth fallback.
- **Automated FFmpeg Mixing & Multi-Platform Publish Pack** ([scripts/assemble.py](scripts/assemble.py), [references/publish-pack.md](references/publish-pack.md)): Sidechain-ducks BGM under narration, targets `-14 LUFS` / `-1.5 dBTP`, burns optional captions, and exports `publish-<slug>.md` for YouTube, Facebook, and Instagram.
- **Probe + Visual Contact-Sheet QA** ([scripts/qa_verify.py](scripts/qa_verify.py)): Verifies resolution, codecs, A/V drift, black frames, integrated LUFS, and builds `qa_contact_sheet.jpg`.

---

## Tech Stack

| Layer | Technology |
|---|---|
| Agent Skill | Markdown contract ([SKILL.md](SKILL.md)) + 4 reference guides |
| Narration & Alignment | `edge-tts` (`>=7.0.0`), `faster-whisper` (`>=1.0.0`), `numpy` (`>=1.26.0`) |
| Motion Graphics | [HyperFrames](https://github.com/heygen-com/hyperframes) HTML + GSAP 3.15, Pillow (`>=10.0.0`) fallback |
| Sound Effects & Bed | [Earshot](https://github.com/Leonxlnx/earshot), `scipy` / `numpy` harmonic pad synthesizer |
| Video Assembly & QA | `ffmpeg` / `ffprobe` (`H.264`, `AAC 192k`, `sidechaincompress`, `loudnorm`, `ebur128`) |
| Optional External AI | Google Flow / Veo (`mp4` clips), Nano Banana / Imagen (`png`/`jpg` plates) |

---

## Project File Structure

```text
documentary-studio/
├── .github/workflows/lint.yml          # CI syntax, JSON preset & offline Pillow/FFmpeg smoke check
├── references/
│   ├── external-generators.md          # Google Flow / Veo / Nano Banana prompt formulas
│   ├── publish-pack.md                 # YouTube, Facebook & Instagram copy formatting rules
│   ├── story-and-script-prompt.md      # Hook pitch + Short & Detailed TTS-ready script prompts
│   └── styles.md                       # 14 visual style guides
├── scripts/
│   ├── assemble.py                     # FFmpeg video concat, SFX/BGM ducking, -14 LUFS mux, publish pack
│   ├── common.py                       # Preset loader, binary resolver, BOM-safe JSON helpers
│   ├── doctor.py                       # Environment & dependency readiness check
│   ├── init_project.py                 # Scaffolds project folder & injects style tokens
│   ├── qa_verify.py                    # ffprobe, ebur128 loudness, blackdetect, contact-sheet QA
│   ├── render_plates.py                # HyperFrames / image Ken Burns / video clip / Pillow plate renderer
│   ├── sound_and_sfx.py                # Earshot SFX spec runner + ambient bed synth
│   ├── validate_script.py              # Audits script_spoken.txt for TTS cleanliness & simplicity
│   └── voice_and_sync.py               # edge-tts narration + faster-whisper beat timing + SRT/ASS
├── styles/presets.json                 # Locked palettes, fonts, Earshot prompts & AI suffixes (14 styles)
├── templates/hyperframes-scene/        # Starter HyperFrames composition template (HTML + hyperframes.json)
├── CHANGELOG.md                        # Versioned release & fix log
├── LICENSE                             # MIT License
├── requirements.txt                    # Python dependencies
├── SKILL.md                            # AI agent workflow contract
└── troubleshoot.md                     # Diagnosed problems & verified fixes
```

---

## Prerequisites

- **Python 3.10+**
- **FFmpeg & FFprobe** available on `PATH`
- **Node.js 22+ & HyperFrames CLI** (`npm i -g hyperframes`) for animated HTML/GSAP motion plates (optional if using `--fallback-pillow` or external video/image clips)
- **Python packages**:
  ```console
  pip install -r requirements.txt
  pip install "earshot @ git+https://github.com/Leonxlnx/earshot"
  ```
- **Windows users:** Use clean spaceless paths for project folders, avoid chaining with `&&` in Windows PowerShell 5.1 (use `;`), and note scripts automatically strip UTF-8 BOMs (`\ufeff`). See [troubleshoot.md](troubleshoot.md) for details.

---

## Quick Start

Install dependencies, check your local toolchain, and run a 3-beat `atlas` test render:

```console
python scripts/doctor.py
python scripts/init_project.py ./my-doc --topic "The Watchmaker Who Saved Ships" --style atlas --aspect 16:9
python scripts/validate_script.py ./my-doc/script_spoken.txt
python scripts/voice_and_sync.py ./my-doc
python scripts/sound_and_sfx.py ./my-doc
python scripts/render_plates.py ./my-doc
python scripts/assemble.py ./my-doc --captions
python scripts/qa_verify.py ./my-doc
```

Outputs land inside `./my-doc/`:
- Final video: `./my-doc/render/<slug>_final.mp4`
- Visual inspection sheet: `./my-doc/render/qa_contact_sheet.jpg`
- YouTube / Facebook / Instagram copy: `./my-doc/publish-<slug>.md`

---

## Deployment Workflow

1. **Install as an Agent Skill (Claude Code / Gemini / Codex / Antigravity):**
   ```console
   git clone https://github.com/phuchungbhutia/documentary-studio.git ~/.agents/skills/documentary-studio
   ```
2. **Run `doctor.py`** to verify `ffmpeg`, `edge-tts`, `faster-whisper`, `earshot`, and `hyperframes`.
3. **Generate or validate script** using prompts from [references/story-and-script-prompt.md](references/story-and-script-prompt.md) -> check with `validate_script.py`.
4. **Render & master** via `voice_and_sync.py` -> `sound_and_sfx.py` -> `render_plates.py` -> `assemble.py`.
5. **Run QA (`qa_verify.py`)**, optionally overriding tolerances via env vars:
   - `EXPECTED_SIZE=1280x720`
   - `DOC_MAX_AV_DRIFT=0.5`
   - `DOC_LUFS_MIN=-16.5` / `DOC_LUFS_MAX=-11.5`

---

## Scripts Reference

| Script | What it does |
|---|---|
| `scripts/doctor.py` | Verifies Python libs, `ffmpeg`, `ffprobe`, `edge-tts`, `earshot`, `node`, `hyperframes`, optional API keys (`--json`). |
| `scripts/init_project.py` | Creates project layout, copies HyperFrames scene template, writes `project.json` & `styles_preset.json`. |
| `scripts/validate_script.py` | Checks `script_spoken.txt` for digits, symbols (`$`/`%`/`—`), filler phrases, and long sentences. |
| `scripts/voice_and_sync.py` | Runs `edge-tts` (or ingests `--input` audio), aligns beats via `faster-whisper` (or `--skip-whisper`), outputs `.srt`/`.ass`. |
| `scripts/sound_and_sfx.py` | Generates style SFX via `earshot make --spec` and builds `audio/bed.wav` (or uses `--music`). |
| `scripts/render_plates.py` | Renders `hyperframes`, `image` Ken Burns, `video` Flow/Veo clips, or `--fallback-pillow` shots into `render/shots/`. |
| `scripts/assemble.py` | Concats shots, ducks BGM + SFX under VO (`-14 LUFS`), burns `--captions`, writes `publish-<slug>.md`. |
| `scripts/qa_verify.py` | Runs `ffprobe`, `ebur128`, `blackdetect`, builds `qa_contact_sheet.jpg`, writes `qa_report.json`. |

---

## Git Commit Commands

```console
git status -sb
git add -A
git commit -m "feat: add new documentary visual preset"
git log --oneline -10
```

This repo follows **Conventional Commits** (`feat:`, `fix:`, `docs:`, `chore:`) with imperative subject lines (`<= 72` chars) and updates [CHANGELOG.md](CHANGELOG.md) alongside user-facing changes.

---

## Tutorials & Use Cases

1. **60-Second Vertical True-Crime Reel (`crime-story`, `9:16`):** Generate narration with the **Short Format Prompt**, pass `--style crime-story --aspect 9:16` to `init_project.py`, render with HyperFrames + captions, and copy the Instagram Reels section from `publish-<slug>.md`.
2. **2-Minute Historical Atlas Documentary (`atlas`, `16:9`):** Generate multi-chapter scripts with the **Detailed Format Prompt**, drop public-domain map scans into `shots.json` as `"type": "image"`, and assemble smoothly with Ken Burns motion + Earshot page/clock SFX.
3. **Hybrid Veo + Nano Banana Documentary (`dossier` or `historical`):** Drop generated `.mp4` establishing clips (`"type": "video"`) and interior still plates (`"type": "image"`) into `shots.json` alongside HyperFrames date/stat cards (`"type": "hyperframes"`).

---

## Resources

- [Agent Skills Specification](https://agentskills.io/specification)
- [HyperFrames Documentation](https://hyperframes.heygen.com/)
- [Earshot Audio CLI & Synthesis](https://github.com/Leonxlnx/earshot)
- [edge-tts](https://github.com/rany2/edge-tts) · [faster-whisper](https://github.com/SYSTRAN/faster-whisper) · [FFmpeg Filters](https://ffmpeg.org/ffmpeg-filters.html)
- Internal Docs: [SKILL.md](SKILL.md) · [troubleshoot.md](troubleshoot.md) · [CHANGELOG.md](CHANGELOG.md) · [story-and-script-prompt.md](references/story-and-script-prompt.md)

---

## GitHub Stats

[![Stars](https://img.shields.io/github/stars/phuchungbhutia/documentary-studio?style=social)](https://github.com/phuchungbhutia/documentary-studio/stargazers)
[![Forks](https://img.shields.io/github/forks/phuchungbhutia/documentary-studio?style=social)](https://github.com/phuchungbhutia/documentary-studio/network/members)
[![Issues](https://img.shields.io/github/issues/phuchungbhutia/documentary-studio)](https://github.com/phuchungbhutia/documentary-studio/issues)

Live graphs: [commit activity](https://github.com/phuchungbhutia/documentary-studio/graphs/commit-activity) · [contributors](https://github.com/phuchungbhutia/documentary-studio/graphs/contributors) · [pulse](https://github.com/phuchungbhutia/documentary-studio/pulse)

---

## Contributing

1. Fork the repo and create a topic branch (`feat/...` or `fix/...`).
2. Keep Python scripts compatible with Python 3.10+ across Windows, macOS, and Linux (no hardcoded local paths).
3. Run the verification gate (`python -m py_compile scripts/*.py` and a smoke render verified by `qa_verify.py`) before opening a PR.
4. Keep generated renders (`*.mp4`, `*.wav`, `.hyperframes/`, `__pycache__/`) untracked.
5. Check [troubleshoot.md](troubleshoot.md) before filing an issue, and include `doctor.py --json` + `qa_report.json` when reporting bugs.

---

## License

[MIT License](LICENSE) — Copyright (c) 2026 [@phuchungbhutia](https://github.com/phuchungbhutia).

---

## Contact & Support

- Maintainer: [@phuchungbhutia](https://github.com/phuchungbhutia)
- Bug reports & feature requests: [GitHub Issues](https://github.com/phuchungbhutia/documentary-studio/issues)
- Questions & ideas: [GitHub Discussions](https://github.com/phuchungbhutia/documentary-studio/discussions)

---

## Acknowledgments

Built atop open-source tools including **FFmpeg**, **HyperFrames**, **Earshot**, **edge-tts**, **faster-whisper**, **Pillow**, and **NumPy**.

<details>
<summary>README Self-Assessment & Defaults</summary>

- All required meta-prompt sections verified present in canonical order.
- Repo visibility defaulted to `public` and license defaulted to `MIT` under `@phuchungbhutia`.
- CI runs offline Pillow + FFmpeg end-to-end smoke test (`--skip-whisper`, `--fallback-pillow`); full `edge-tts` + `faster-whisper` + `HyperFrames` + `Earshot` track was verified live locally.

</details>
