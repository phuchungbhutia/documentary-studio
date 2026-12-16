# External AI Video & Image Generators Guide (Google Flow / Veo / Nano Banana)

Use this guide when **Track B (External Generators)** is enabled for a shot instead of (or alongside) **HyperFrames** motion graphics.

---

## 1. Hybrid Shot Routing in `shots.json`

Every shot in `<project>/shots.json` carries a `type`:
- `"hyperframes"` — Rendered locally 100% free from HTML/SVG/GSAP/Three.js (`templates/hyperframes-scene/`). Ideal for titles, maps, charts, dossiers, timelines, and diagrams.
- `"image"` — Still plate (archival photo, Wikimedia image, or **Nano Banana / Gemini / Imagen** output) animated smoothly with FFmpeg Ken Burns zoom/pan + grain.
- `"video"` — External AI video clip (**Google Flow / Veo** or user footage) trimmed/speed-matched and color-graded into the exact beat duration.

Mix them freely on one timeline: e.g., Flow/Veo establishing shots + Nano Banana archival interiors + HyperFrames interactive maps/charts.

---

## 2. Google Flow / Veo Video Prompt Formula

Always leave **zero baked text** on generated clips so captions, dates, and labels are rendered sharply in HyperFrames/FFmpeg.

```text
[SHOT TYPE & MOTION]: Smooth slow cinematic tracking shot / subtle handheld / static tripod
[SUBJECT & ACTION]: Who/what is in frame and one physical action occurring naturally (no lip-sync)
[ERA & ENVIRONMENT]: Exact year/decade, weather, architectural details, authentic wardrobe/props
[LIGHTING & CAMERA]: Warm tungsten lamp / overcast archival daylight / sodium streetlamp fog, 35mm film lens
[STYLE SUFFIX]: <copy `prompt_suffix` from styles/presets.json for the chosen style>
```

**Flow / Veo Practical Rules:**
- Generate `5–8s` clips cleanly at native aspect (`16:9` or `9:16`), then let `scripts/render_plates.py` trim or slow (`0.85x–1.0x`) to exact Whisper beat durations without jump cuts.
- Keep spoken characters turned 3/4 away or silent in atmospheric shots so narration never clashes with unsynced mouth movement.
- For visual continuity across two shots of the same place/character, feed the last clean frame (or character sheet) into Flow/Veo's image-to-video reference slot.

---

## 3. Nano Banana / Gemini Image Prompt Formula

Use for atmospheric historical reconstructions, textured backgrounds, cut-out props, or stylized scenes (`3:2` or `16:9` for landscape; `9:16` for vertical).

```text
[COMPOSITION]: Wide establishing / Medium flatlay / Close-up detail with clean negative space for titles
[SUBJECT]: Concrete objects, environment, era-accurate artifacts (NO famous living/historical real-person portraits — use authentic public-domain archives for real people)
[STYLE LOCK]: <copy `prompt_suffix` from styles/presets.json>
```

Save external clips/images into `<project>/assets/clips/` or `<project>/assets/images/` and reference their relative paths in `shots.json`.
