# Visual Styles Reference (14 Modular Documentary Styles)

All 14 styles live as structured presets in `styles/presets.json`. Pass `--style <id>` to `init_project.py` to lock colors, fonts, caption styling, Earshot SFX prompts, BPM mood bed, and AI generator prompt suffixes automatically.

---

### 1. `crime-story` — Noir Case File
- **Look:** Charcoal obsidian (`#0F1115`), slate cards (`#1B1E26`), evidence crimson (`#C93B32`), warm brass timestamps (`#E0A458`), vignette + subtle 35mm grain.
- **Typography:** `Georgia` headlines + `Courier New` case timestamps & evidence tags.
- **Motion & Cuts:** Slow push-ins (`1.00 -> 1.07`), hard cuts on interrogation turns, evidence pins & red lines connecting suspects.
- **Earshot SFX & Bed:** Camera shutter, low thump, paper file sliding; dark tension bed (`82 BPM`).
- **Best For:** Unsolved mysteries, heists, espionage, cold cases.

### 2. `explainer` — Modern Visual Explainer
- **Look:** Deep slate navy (`#111622`), crisp slate cards (`#1C2436`), electric cyan (`#38BDF8`) and amber (`#FBBF24`) callouts.
- **Typography:** `Bahnschrift` bold display + `Segoe UI` clean body, optional highlight-pill captions.
- **Motion & Cuts:** Snappy ease-out entrances (`0.35s`), split before/after comparison cards, metric counters.
- **Earshot SFX & Bed:** Soft air swoosh, rounded pop, wooden click; curious bright bed (`104 BPM`).
- **Best For:** How-things-work stories, policy breakdowns, tech/engineering incidents.

### 3. `2d` — Flat Vector & Parallax Cutouts
- **Look:** Warm gallery paper (`#F4EFE6`), crisp white cards (`#FFFFFF`), dark charcoal outlines (`#1E1D24`), terracotta (`#E05A47`) and slate blue (`#2A6F97`).
- **Typography:** `Bahnschrift` headlines + clean outline captions.
- **Motion & Cuts:** Foreground/midground/background parallax drift, bold flat shapes, clean directional wipes.
- **Earshot SFX & Bed:** Paper swoosh, fingertip tap, page turn; upbeat curious bed (`100 BPM`).
- **Best For:** Clear educational narratives, kid-friendly stories, everyday analogies.

### 4. `3d` — 3D Miniature Diorama / Three.js
- **Look:** Cool studio indigo (`#131926`), tactile clay/painted wood surfaces, safety orange (`#F97316`) and sky blue (`#38BDF8`) accents, soft contact shadows.
- **Typography:** `Bahnschrift` crisp titles + bottom centered clean-outline captions.
- **Motion & Cuts:** Smooth orbit/crane camera arcs (Three.js or Veo miniature tilt-shift clips), steady glides.
- **Earshot SFX & Bed:** Soft wooden thump, gentle camera whoosh, light knock (`96 BPM`).
- **Best For:** Physical causes/effects, disasters, bridges/ships/machines, "what happened inside".

### 5. `animated` — Boiling-Ink Story
- **Look:** Off-white storybook paper (`#EFE6D2`), warm brown ink (`#2B1D16`), burnt sienna (`#B8402F`), sunlit yellow (`#F5C842`), subtle 12fps line-boil SVG turbulence.
- **Typography:** `Georgia` storybook serif + warm serif accent captions.
- **Motion & Cuts:** Anticipation -> bounce -> settle on characters/props, soft dissolves between story beats.
- **Earshot SFX & Bed:** Dry brush swipe, gentle cork pop, soft tap; warm hopeful bed (`92 BPM`).
- **Best For:** Fables, biographical character vignettes, folklore, gentle kid-friendly stories.

### 6. `science` — Deep-Space & Schematic
- **Look:** Deep navy-purple (`#0C0830`), indigo cards (`#17124A`), glowing cyan (`#22D3EE`) & magenta (`#F472B6`) callouts, subtle twinkling starfield or blueprint grid.
- **Typography:** `Bahnschrift` geometric labels + pill callouts (`<= 3` words per pill).
- **Motion & Cuts:** Scale zooms, glowing orbit reveals, cross-section highlights with halo pulse.
- **Earshot SFX & Bed:** Soft digital click, smooth whoosh, gentle glass chime (`98 BPM`).
- **Best For:** Space, physics, medicine, biology, climate, scale-comparison explainers.

### 7. `paper` — Cut-Paper & Newsprint Collage
- **Look:** Aged parchment (`#E9DFC8`), newsprint cream (`#F6F0E1`), ink (`#231F1B`), stamp red (`#B9382C`), navy (`#355C7D`), realistic multi-layer drop shadows & paper fiber overlay.
- **Typography:** `Georgia` editorial headlines + `Courier New` clipping quotes.
- **Motion & Cuts:** Layered cardstock slides, torn-edge reveals, tactile stop-motion angle snaps (`+/- 1.5 deg`).
- **Earshot SFX & Bed:** Scissor snip, crisp page turn, heavy paper card sliding (`94 BPM`).
- **Best For:** Print-era scandals, journalism stories, inventions, literary histories.

### 8. `dossier` — Archival Classified Desk
- **Look:** Dark oak tabletop (`#1A1410`), aged cream paper (`#EFE3C6`), ink (`#1E1915`), classified red (`#B32B24`), brass gold (`#C89B3C`).
- **Typography:** `Courier New` typewriter memos + red rubber stamp reveals (`TOP SECRET`, dates, case IDs).
- **Motion & Cuts:** Overhead flatlay camera pan across desk prints, telegram ribbons, clipped archival photos.
- **Earshot SFX & Bed:** Mechanical typewriter hits, wooden desk drawer opening, rubber stamp thump; tense dark bed (`88 BPM`).
- **Best For:** Cold War espionage, classified leaks, colonial/diplomatic treaties, historical investigations.

### 9. `inkwash` — Shui-Mo Ink + Single Color Accent
- **Look:** Textured Xuan cream (`#EFE9DA` / `#F8F4EA`), wet sumi-e ink (`#1F1B18`), misty wash bands, **exactly one vivid accent hue** (`#008B99` teal or `#C8102E` crimson) isolated against monochrome ink.
- **Typography:** Dual-font contrast (`Bahnschrift` base + `Georgia` bold-italic accent keyword).
- **Motion & Cuts:** Slow misty dissolves (`0.3–0.5s`), gentle vertical drift, ink-ripple pulse on payoffs.
- **Earshot SFX & Bed:** Water droplet plip, ink brush stroke, quiet bamboo wind; pentatonic ink bed (`72 BPM`).
- **Best For:** East Asian / Himalayan legends, philosophical parables, quiet character tales, martial/historical reels.

### 10. `atlas` — Vintage Engraved Atlas
- **Look:** Tea-stained cartographic parchment (`#DFD1B4` / `#EFE5CE`), iron-gall ink (`#292018`), burgundy route ink (`#8F2D24`), faded sea teal (`#2C5E6B`), fine lat/lon graticule lines.
- **Typography:** `Georgia` small-caps sea/mountain labels & compass rose badges.
- **Motion & Cuts:** Long stately pans over engraved borders, hand-drawn dashed voyage/border lines animating over time.
- **Earshot SFX & Bed:** Unrolling parchment, pocket compass click, fountain pen scratch (`86 BPM`).
- **Best For:** Exploration voyages, Silk Road/Himalayan kingdoms, 17th–19th century border treaties.

### 11. `maps` — Modern Geopolitical & Tactical Maps
- **Look:** Dark tactical relief (`#0D1520`), slate ocean (`#162232`), alert red (`#EF4444`) & cyan (`#38BDF8`) vector pins/arcs, coordinate ticks.
- **Typography:** `Bahnschrift` uppercase tactical callouts + metric distance/date badges.
- **Motion & Cuts:** Fast map zoom-ins, glowing great-circle route arcs, pulsing city markers, rapid tactical cuts.
- **Earshot SFX & Bed:** Radar sonar ping, brisk map swoosh, tactical switch click (`96 BPM`).
- **Best For:** Modern conflicts, smuggling routes, geopolitics, border standoffs, aviation/maritime incidents.

### 12. `finance` — Editorial Finance & Economics
- **Look:** Slate terminal charcoal (`#0F1419`), cool glass cards (`#1A212B`), gain emerald (`#10B981`) & loss coral (`#F43F5E`).
- **Typography:** `Georgia` authoritative headlines + `Bahnschrift` tabular numbers (`tabular-nums`).
- **Motion & Cuts:** Animated SVG ticker lines, bar-chart race transitions, crisp callout boxes for exact dollar amounts.
- **Earshot SFX & Bed:** Modern camera shutter, mechanical key tap, subtle coin clink (`102 BPM`).
- **Best For:** Market crashes, corporate frauds, hyperinflation, currency/banking history.

### 13. `historical` — Museum Chronicle & Archival Plates
- **Look:** Museum obsidian matte (`#181411`) framing warm sepia plates (`#E6DBC4`), gilt gold (`#B57E38`) and crimson (`#8C2F28`) rule lines.
- **Typography:** `Georgia` classic serif chapter headings + clean centered lower-third subtitles.
- **Motion & Cuts:** Dignified Ken Burns sweeps (`3.5–5.5s` holds), gentle cross-dissolves (`0.4s`), brass date plaques.
- **Earshot SFX & Bed:** Archive book page turn, quiet clock tick, soft wood creak; warm cinematic string pad (`80 BPM`).
- **Best For:** Biographies, empire/dynasty series, cultural heritage chronicles, multi-episode history series.

### 14. `mystery` — Declassified Analog Incident
- **Look:** Deep night (`#0B0D10`), CRT slate (`#151921`), amber phosphor (`#F59E0B`), cool monitor blue (`#38BDF8`), subtle CRT vignette & analog timestamp counter.
- **Typography:** `Courier New` monospace telemetry + stark single-line captions.
- **Motion & Cuts:** Flashlight vignette sweeps, redacted-bar blackouts revealing key words on voice cue.
- **Earshot SFX & Bed:** Cassette deck click, brief radio static burst, distant latch (`78 BPM`).
- **Best For:** Unexplained phenomena, radar/space anomalies, lost expeditions, Cold War close calls.
