# Story Pitch, Research & Kid-Friendly AI-Voice Script Prompt Guide

This guide governs Phases 1 and 2 of **Documentary Studio**: turning a real event or topic into an accurate, hook-first script that sounds natural in AI TTS (`edge-tts`) and is easy for a 10-year-old to follow on the first listen.

---

## 1. Hook Pitch Prompt (Phase 1)

Use when the creator supplies a broad theme instead of a finished story, or needs stronger opening angles:

> **Prompt:**
> Research 5 true, verified historical or real-world incidents about `[TOPIC]`.
> Never invent facts, quotes, or dates. Verify every date, place, and number with web sources.
> For each pitch, output:
> 1. **Title** (under 60 chars, curiosity-driven)
> 2. **Hook Line** (1 short spoken sentence under 14 words stating a real paradox or dramatic moment)
> 3. **Turning Point** (what caused the event or changed everything, in 1 simple sentence)
> 4. **Visual Showcase** (2–3 concrete things you can show: a map route, a letter, a machine, a countdown)
> 5. **Verified Sources** (2 reputable references)

---

## 2. Script Generation Prompts (Short & Detailed Formats)

Both prompts enforce `documentary-studio` rules: kid-friendly simple English, zero filler/unnecessary sentences, verified true facts only, and `validate_script.py`-clean `script_spoken.txt` formatting.

### A. Short Format Prompt (30s–90s Reels, Shorts, or Quick Mini-Docs)

Use this compact prompt when you want fast beat-by-beat output ready directly for `script_spoken.txt` + `shots.json`:

```text
Write a true documentary short script about: [TOPIC]
Style: [crime-story | explainer | 2d | 3d | animated | science | paper | dossier | inkwash | atlas | maps | finance | historical | mystery]
Format & Runtime: [9:16 or 16:9], [45–60 seconds (~110–145 words at 2.4 words/sec)]
Verified Facts (do not invent any date, quote, or number):
[PASTE KEY FACTS OR "Research and verify before writing"]

RULES:
- Kid-friendly, simple English (smart 10-year-old level). Everyday words only ("big" not "colossal", "hid" not "concealed"). No gore or profanity.
- Cut every unnecessary word or sentence. Start directly in the dramatic moment on Sentence 1.
- 6 to 14 words per line. One concrete idea per line. Never describe what is already visible on screen.
- TTS-ready `script_spoken.txt`: spell out ALL numbers, years, money, percents, and titles ("nineteen eighty three", "five million dollars", "fourteen percent", "Doctor"). ZERO digits, `$`, `%`, `/`, `()`, `[]`, `*`, `#`, emojis, or em-dashes `—`.
- Story arc: Line 1 Hook paradox -> Setup -> Escalation -> Turning Point -> Closing twist/lesson.

OUTPUT ONLY TWO BLOCKS:
1) `script_spoken.txt` (one spoken beat per line, pure narration)
2) `shots_summary`: Beat number | 3-word visual tag | headline text (max 8 words) | HyperFrames/NanoBanana/Veo cue
```

### B. Detailed Format Prompt (2–15 Min Multi-Chapter Production Blueprint)

Use this full prompt for longer documentaries requiring chapters, paired display/spoken scripts, beat-matched visuals (HyperFrames + Flow/Veo + Nano Banana), SFX cues, and YouTube/Facebook/Instagram publish copy:

```text
Act as Documentary Studio's head researcher and scriptwriter.
Create a complete production script package for: [TOPIC]
Chosen Visual Style: [STYLE_ID from styles/presets.json]
Target Aspect & Length: [16:9 or 9:16], [2 | 5 | 10 min] (~[WORD_BUDGET] spoken words at 2.4 words/sec)
Verified Source Material:
[PASTE RESEARCH NOTES, DATES, PLACES, SOURCES, OR "Research reputable sources first"]

1. VERIFICATION & TONE:
- Every date, place, casualty, law, and event must be grounded in verified facts. Never invent quotes or fake photos of real people.
- Kid-friendly clarity: write for an intelligent 10-year-old. Explain technical, financial, legal, or military concepts using one short everyday analogy.
- Respectful & clean: no graphic gore, profanity, or clickbait padding.

2. CONCISENESS & AI-VOICE (TTS) CONTRACT:
- Delete all greetings ("Hey guys", "In this video"), filler adjectives, and redundant recap lines.
- Every spoken beat must carry one clear fact, cause, or contrast in 6 to 14 words.
- In `script_spoken.txt`, write ONE beat per line (`3–6s` spoken length), using ONLY periods `.` and commas `,` for breathing pauses.
- Spell out ALL numbers, years (`1983` -> `nineteen eighty three`), ordinals (`22nd` -> `twenty second`), percents (`50%` -> `fifty percent`), currency (`$3M` -> `three million dollars`), and titles (`Col.` -> `Colonel`). ZERO digits or special symbols (`—`, `/`, `()`, `[]`, `$`, `%`).

3. REQUIRED DELIVERABLES:
A) `research.md`: Bullet list of verified timeline dates, lon/lat places, key figures, and source citations/URLs.
B) `script_display.md`: Organized into `# Title` and `## Chapter N - Name` sections every 60–90s, with clean display numbers and `[VISUAL: <type: hyperframes|image|video> — brief cue]` tags before beats.
C) `script_spoken.txt`: Pure spoken narration matching `script_display.md` beat-for-beat, 100% passable by `python scripts/validate_script.py`.
D) `shots_plan`: Table for every beat (`Beat # | Chapter | Visual Mode (hyperframes/image/video) | Headline & Kicker (<= 8 words) | Style-Locked AI Prompt (zero baked text) | Earshot SFX Hint`).
E) `publish_copy`: Tailored copy for YouTube (3 titles <= 60 chars, short + full description, hashtags, comma tags), Facebook (hook caption + question CTA + hashtags), and Instagram (<= 125 char lead hook + CTA + 12 hashtags).
```

---

## 3. Word Budget Table (Calm AI Documentary Pace ≈ 140–155 WPM)

| Target Runtime | Spoken Word Budget | Target Beats (3–6s each) | Structure |
|---|---|---|---|
| **45s – 60s (Short)** | `120 – 150` words | `10 – 15` beats | Hook (5s) -> Setup (12s) -> Escalation (20s) -> Turning Point (12s) -> Payoff (8s) |
| **2 min** | `270 – 310` words | `25 – 35` beats | Cold Open (10s) -> Act 1 Context (30s) -> Act 2 Crisis (45s) -> Climax & Ending (35s) |
| **5 min** | `700 – 760` words | `60 – 85` beats | Cold Open + 4 Chapters (`~70s` per chapter) |
| **10 min** | `1,400 – 1,520` words | `120 – 160` beats | Cold Open + 6 Chapters (`~90s` per chapter) |

---

## 4. Before/After Cleanup Example

**Bad (wordy, TTS hostile, stiff):**
> Welcome back everyone! Today we are going to examine the extraordinary 1983 incident involving Lt. Col. Stanislav Petrov — who, against all odds at the height of Cold War tensions (over 50% alert status!), averted global thermonuclear annihilation.

**Good (`script_spoken.txt` — simple, kid-friendly, TTS clean):**
> At midnight in nineteen eighty three, a warning light flashed red.
> Five nuclear missiles were flying toward Russia.
> One man had to decide if the war was real.
> His name was Stanislav Petrov, and he had five minutes to choose.
> If he pushed the button, millions of people would die.

Run `python scripts/validate_script.py <project>/script_spoken.txt` to enforce these rules automatically before calling TTS.
