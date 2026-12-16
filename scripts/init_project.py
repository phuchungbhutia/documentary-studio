#!/usr/bin/env python3
"""Scaffold a new Documentary Studio project folder with locked style tokens."""
from __future__ import annotations

import argparse
import datetime as dt
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import TEMPLATES_DIR, get_style, resolve_dims, save_json, slugify  # noqa: E402


def render_hf_html(
    style_id: str,
    width: int,
    height: int,
    duration: float,
    kicker: str,
    headline: str,
    subtitle: str,
    badge: str,
) -> str:
    st = get_style(style_id)
    tpl = (TEMPLATES_DIR / "hyperframes-scene" / "index.html").read_text(encoding="utf-8")
    headline_size = 64 if width >= height else 52
    replacements = {
        "__WIDTH__": str(width),
        "__HEIGHT__": str(height),
        "__DURATION__": f"{duration:.4f}",
        "__BG__": st["bg"],
        "__SURFACE__": st["surface"],
        "__INK__": st["ink"],
        "__MUTED__": st["muted"],
        "__ACCENT__": st["accent"],
        "__ACCENT2__": st["accent2"],
        "__TITLE_FONT__": st["title_font"],
        "__BODY_FONT__": st["body_font"],
        "__HEADLINE_SIZE__": str(headline_size),
        "__STYLE_ID__": style_id,
        "__KICKER__": kicker,
        "__HEADLINE__": headline,
        "__SUBTITLE__": subtitle,
        "__BADGE__": badge,
    }
    for k, v in replacements.items():
        tpl = tpl.replace(k, v)
    return tpl


def main() -> int:
    ap = argparse.ArgumentParser(description="Initialize a documentary-studio project folder.")
    ap.add_argument("project_dir", help="Target directory for the project")
    ap.add_argument("--topic", default="Untitled True Story", help="Story topic or title")
    ap.add_argument("--style", default="dossier", help="Style ID from styles/presets.json")
    ap.add_argument("--aspect", default="", help="16:9, 9:16, or 1:1 (defaults to style aspect)")
    ap.add_argument("--voice", default="en-US-AndrewNeural", help="edge-tts voice name")
    ap.add_argument("--rate", default="-4%", help="edge-tts rate (e.g. -4%)")
    args = ap.parse_args()

    st = get_style(args.style)
    aspect = args.aspect or st.get("aspect_default", "16:9")
    width, height = resolve_dims(aspect)
    proj = Path(args.project_dir).resolve()
    slug = slugify(args.topic)

    for sub in ["assets/images", "assets/clips", "assets/sfx", "audio", "render/shots", "hyperframes"]:
        (proj / sub).mkdir(parents=True, exist_ok=True)

    meta = {
        "topic": args.topic,
        "slug": slug,
        "style": args.style,
        "style_label": st["label"],
        "aspect": aspect,
        "width": width,
        "height": height,
        "fps": 30,
        "tts_voice": args.voice,
        "tts_rate": args.rate,
        "created_at": dt.datetime.now(dt.timezone.utc).isoformat(),
    }
    save_json(proj / "project.json", meta)
    save_json(proj / "styles_preset.json", st)

    if not (proj / "script_spoken.txt").exists():
        (proj / "script_spoken.txt").write_text(
            "One night in nineteen eighty three, a quiet room held the fate of the world.\n"
            "One false alarm changed history forever.\n",
            encoding="utf-8",
        )
    if not (proj / "script_display.md").exists():
        (proj / "script_display.md").write_text(
            f"# {args.topic}\n\n"
            "## Chapter 1 - Hook\n"
            "- [BEAT: Title plate] One night in 1983, a quiet room held the fate of the world.\n"
            "- [BEAT: Turning point] One false alarm changed history forever.\n",
            encoding="utf-8",
        )
    if not (proj / "shots.json").exists():
        save_json(proj / "shots.json", {"style": args.style, "fps": 30, "shots": []})

    hf_json = (TEMPLATES_DIR / "hyperframes-scene" / "hyperframes.json").read_text(encoding="utf-8")
    (proj / "hyperframes" / "hyperframes.json").write_text(hf_json, encoding="utf-8")
    (proj / "hyperframes" / "index.html").write_text(
        render_hf_html(
            args.style,
            width,
            height,
            4.0,
            kicker=st["label"],
            headline=args.topic,
            subtitle="True Documentary Story",
            badge=aspect,
        ),
        encoding="utf-8",
    )

    print(f"Initialized documentary project at: {proj}")
    print(f"Style: {args.style} | Format: {aspect} ({width}x{height} @ 30fps)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
