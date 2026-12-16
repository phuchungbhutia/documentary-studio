---
name: documentary-studio
description: Use when building an end-to-end true-story documentary, historical dossier, crime story, or visual explainer video from hook pitch to final MP4 across any visual style using either the free local stack (edge-tts, faster-whisper, Earshot, HyperFrames, FFmpeg) or external AI video/image generators.
---

# Documentary Studio

End-to-end true-story documentary and visual explainer studio. Pairs strict editorial & kid-friendly AI-voice scriptwriting rules with **14 distinct visual styles** and a **portable Python + FFmpeg + Earshot + HyperFrames** pipeline that produces verified, loudnorm-mastered MP4s with publish packs.

Two supported production tracks feed the same assembly & QA pipeline:
- **Track A — 100% Free Local Open-Source Stack:** `edge-tts` (narration) -> `faster-whisper` (word alignment & subtitles) -> **HyperFrames** (HTML/SVG/GSAP/Three.js motion graphics & animated style cards) + **Pillow/FFmpeg** motion plates -> **Earshot** (SFX bank + synthesis) + local mood bed -> **FFmpeg** mastering & QA.
- **Track B — External AI Generators:** Google Flow / Veo clips and Nano Banana / Imagen / archival still plates integrated into `shots.json` (`type: "video"` or `"image"`), processed through the exact same timing, Earshot sound design, FFmpeg ducking/loudnorm, and QA scripts.

---

## Upfront Intake (Ask Once, Then Run Straight Through)

Check what the user already provided and ask **once** (never pause for `next`/`start` at every sub-step) for any missing items:
1. **Topic / True Story** (or ask to pitch 5–10 verified hook ideas).
2. **Visual Style** (pick one of the 14 styles in `references/styles.md`: `crime-story`, `explainer`, `2d`, `3d`, `animated`, `science`, `paper`, `dossier`, `inkwash`, `atlas`, `maps`, `finance`, `historical`, `mystery`).
3. **Format & Length**: `16:9` (`1920x1080`) or `9:16` (`1080x1920`), target runtime (`45s–60s`, `2 min`, `5 min`, `10 min`, etc.).
4. **Inputs**: Supplied script vs auto-research & write; supplied VO audio vs `edge-tts`; supplied clips/photos vs HyperFrames/local plates/AI prompts.

Once inputs and generation permission are confirmed, run Phases 1–8 straight to final delivery.

---

## End-to-End 8-Phase Pipeline

| Phase | Action | Tools / Guide |
|---|---|---|
| **0. Preflight** | Check installed binaries, Python libs, and optional API keys | `python <SKILL>/scripts/doctor.py` |
| **1. Hook Pitch & Facts** | Verify dates, places, numbers via sources (no invented quotes/facts) | [Story & Script Prompt Guide](references/story-and-script-prompt.md) |
| **2. Script & Validation** | Write `script_display.md` + kid-friendly, concise, TTS-ready `script_spoken.txt` | `python <SKILL>/scripts/validate_script.py <proj>/script_spoken.txt` |
| **3. Project Init & Style** | Scaffold project dir, style tokens (`styles/presets.json`), and HyperFrames root | `python <SKILL>/scripts/init_project.py <proj> --style <style> --aspect 16:9` |
| **4. Voice & Word Sync** | Generate `edge-tts` VO (or ingest user WAV/MP3) + `faster-whisper` word & beat timing + `.srt`/`.ass` | `python <SKILL>/scripts/voice_and_sync.py <proj>` |
| **5. Visual Shot Creation** | Render **HyperFrames** dynamic motion plates, Ken Burns image plates, or Veo/Flow clips per `shots.json` | `python <SKILL>/scripts/render_plates.py <proj>` · [14 Styles](references/styles.md) · [External Gen](references/external-generators.md) |
| **6. Earshot SFX & Bed** | Generate style-matched SFX via `earshot` + subtle mood music bed at matching BPM | `python <SKILL>/scripts/sound_and_sfx.py <proj>` |
| **7. FFmpeg Assembly** | Concat/xfade shots to beat timestamps, cue SFX, sidechain-duck BGM, `-14 LUFS` loudnorm, optional captions, generate YT/FB/IG `publish-<slug>.md` | `python <SKILL>/scripts/assemble.py <proj>` · [Publish Guide](references/publish-pack.md) |
| **8. Automated & Visual QA** | Verify `ffprobe` sync/fps/size, zero black/freeze frames, LUFS/TP, build `qa_contact_sheet.jpg`, run `earshot` check if listening models exist | `python <SKILL>/scripts/qa_verify.py <proj>` |

---

## Hard Quality Rules

1. **Simple, Kid-Friendly, AI-Voice-Ready English:** Write short, clear sentences (`6–14` words), everyday words, zero filler or throat-clearing, zero graphic gore, and spell out every number/year/symbol in `script_spoken.txt` (`1983` -> `nineteen eighty three`). Always validate with `validate_script.py`.
2. **Exact Audio-Picture Sync:** Every shot duration in `shots.json` locks to Whisper word/beat timestamps from `voice_and_sync.py`, rounded cleanly to frame boundaries (`30 fps`).
3. **Never Fabricate Historical Photos:** Use real archival/public-domain images for identifiable real people/events, **or** use HyperFrames graphics/maps/cards, **or** generate atmospheric period reconstructions (rooms, ships, landscapes, objects) via Nano Banana / Veo (`no baked text`).
4. **Master Audio Targets:** Integrated loudness `-14.0 LUFS` (`±1.0 LU`), true peak `<= -1.0 dBTP`, music bed sidechain-ducked cleanly beneath narration so every word is crisp.
5. **Visual Contact-Sheet Inspection Mandatory:** Always inspect `<proj>/render/qa_contact_sheet.jpg` after `qa_verify.py` before delivering the final MP4.
