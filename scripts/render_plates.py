#!/usr/bin/env python3
"""Render shot clips from shots.json (HyperFrames, AI/archive images, Veo/Flow videos, or Pillow fallback)."""
from __future__ import annotations

import argparse
import html
import sys
import textwrap
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import (  # noqa: E402
    TEMPLATES_DIR,
    find_bin,
    get_style,
    hf_env,
    load_json,
    run_cmd,
    save_json,
)
from init_project import render_hf_html  # noqa: E402


def default_shots_from_beats(proj: Path, meta: dict, st: dict) -> dict:
    beats = load_json(proj / "audio" / "beats.json")
    shots = []
    for idx, b in enumerate(beats):
        shots.append({
            "id": f"shot_{b['index']:03d}",
            "beat": b["index"],
            "type": "hyperframes",
            "duration": b["duration"],
            "frames": b["frames"],
            "kicker": f"{st['label']} · PART {b['index']}",
            "headline": meta["topic"] if idx == 0 else b["text"],
            "subtitle": b["text"] if idx == 0 else "",
            "badge": meta["aspect"],
        })
    plan = {"style": meta["style"], "fps": meta["fps"], "shots": shots}
    save_json(proj / "shots.json", plan)
    return plan


def _load_font(candidates: list[str], size: int):
    for cand in candidates:
        try:
            return ImageFont.truetype(cand, size)
        except Exception:
            continue
    return ImageFont.load_default()


def render_pillow_plate(out_png: Path, width: int, height: int, st: dict, shot: dict) -> None:
    img = Image.new("RGB", (width, height), st["bg"])
    draw = ImageDraw.Draw(img)

    pad_x = int(width * 0.08)
    pad_top = int(height * 0.12)
    pad_bottom = int(height * 0.23)
    draw.rounded_rectangle(
        [pad_x, pad_top, width - pad_x, height - pad_bottom],
        radius=20,
        fill=st["surface"],
        outline=st["accent"],
        width=4,
    )

    bold_candidates = [
        "arialbd.ttf",
        "DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
        "/System/Library/Fonts/Helvetica.ttc",
    ]
    reg_candidates = [
        "arial.ttf",
        "DejaVuSans.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
        "/System/Library/Fonts/Helvetica.ttc",
    ]
    font_title = _load_font(bold_candidates, 54 if width >= height else 46)
    font_sub = _load_font(reg_candidates, 30 if width >= height else 28)

    kicker = str(shot.get("kicker", st["label"])).upper()
    headline = str(shot.get("headline", ""))
    subtitle = str(shot.get("subtitle", ""))

    draw.text((pad_x + 48, pad_top + 44), kicker, fill=st["accent"], font=font_sub)
    draw.rectangle([pad_x + 48, pad_top + 92, pad_x + 210, pad_top + 98], fill=st["accent2"])

    wrap_w = 34 if width >= height else 24
    y_cursor = pad_top + 132
    for line in textwrap.wrap(headline, width=wrap_w)[:4]:
        draw.text((pad_x + 48, y_cursor), line, fill=st["ink"], font=font_title)
        y_cursor += 68

    if subtitle:
        y_cursor += 24
        for line in textwrap.wrap(subtitle, width=wrap_w + 14)[:3]:
            draw.text((pad_x + 48, y_cursor), line, fill=st["muted"], font=font_sub)
            y_cursor += 42

    out_png.parent.mkdir(parents=True, exist_ok=True)
    img.save(out_png)


def render_image_kenburns(src_img: Path, out_mp4: Path, width: int, height: int, fps: int, frames: int, zoom_dir: int = 1) -> None:
    ffmpeg = find_bin("ffmpeg")
    if not ffmpeg:
        raise RuntimeError("ffmpeg missing")
    # Smooth scale + crop Ken Burns at high internal res to avoid jitter
    scale_up = f"scale={width * 2}:{height * 2}:force_original_aspect_ratio=increase,crop={width * 2}:{height * 2}"
    z_expr = "min(zoom+0.0006,1.12)" if zoom_dir >= 0 else "if(eq(on,1),1.12,max(zoom-0.0006,1.0))"
    vf = (
        f"{scale_up},"
        f"zoompan=z='{z_expr}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={frames}:s={width}x{height}:fps={fps},"
        f"format=yuv420p"
    )
    run_cmd([ffmpeg, "-y", "-i", str(src_img), "-vf", vf, "-t", f"{frames / fps:.3f}", "-r", str(fps), "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", str(out_mp4)])


def render_video_clip(src_vid: Path, out_mp4: Path, width: int, height: int, fps: int, frames: int) -> None:
    ffmpeg = find_bin("ffmpeg")
    if not ffmpeg:
        raise RuntimeError("ffmpeg missing")
    dur = frames / fps
    vf = (
        f"scale={width}:{height}:force_original_aspect_ratio=increase,"
        f"crop={width}:{height},fps={fps},format=yuv420p"
    )
    run_cmd([
        ffmpeg, "-y", "-stream_loop", "-1", "-i", str(src_vid),
        "-t", f"{dur:.3f}", "-vf", vf, "-an",
        "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", str(out_mp4),
    ])


def render_hyperframes_shot(proj: Path, shot: dict, out_mp4: Path, width: int, height: int, fps: int, style_id: str) -> bool:
    npx = find_bin("npx")
    hf_bin = find_bin("hyperframes")
    if not (npx or hf_bin):
        return False

    shot_dir = proj / "render" / f"hf_{shot['id']}"
    shot_dir.mkdir(parents=True, exist_ok=True)
    hf_json = (TEMPLATES_DIR / "hyperframes-scene" / "hyperframes.json").read_text(encoding="utf-8")
    (shot_dir / "hyperframes.json").write_text(hf_json, encoding="utf-8")

    dur = max(0.5, float(shot["frames"]) / fps)
    html_str = render_hf_html(
        style_id=style_id,
        width=width,
        height=height,
        duration=dur,
        kicker=html.escape(str(shot.get("kicker", ""))),
        headline=html.escape(str(shot.get("headline", ""))),
        subtitle=html.escape(str(shot.get("subtitle", ""))),
        badge=html.escape(str(shot.get("badge", ""))),
    )
    (shot_dir / "index.html").write_text(html_str, encoding="utf-8")

    cmd = (
        [npx, "--no-install", "hyperframes"] if npx else [hf_bin]
    ) + ["render", str(shot_dir), "--fps", str(fps), "--output", str(out_mp4)]
    res = run_cmd(cmd, env_extra=hf_env(), check=False)
    return res.returncode == 0 and out_mp4.exists()


def main() -> int:
    ap = argparse.ArgumentParser(description="Render all shot clips from shots.json.")
    ap.add_argument("project_dir")
    ap.add_argument("--fallback-pillow", action="store_true", help="Render plates fast via Pillow+FFmpeg instead of HyperFrames")
    args = ap.parse_args()

    proj = Path(args.project_dir).resolve()
    meta = load_json(proj / "project.json")
    st = get_style(meta["style"])
    width, height, fps = int(meta["width"]), int(meta["height"]), int(meta.get("fps", 30))

    plan = load_json(proj / "shots.json")
    if not plan.get("shots"):
        plan = default_shots_from_beats(proj, meta, st)

    shots_dir = proj / "render" / "shots"
    shots_dir.mkdir(parents=True, exist_ok=True)

    for idx, shot in enumerate(plan["shots"]):
        out_mp4 = shots_dir / f"{shot['id']}.mp4"
        frames = int(shot.get("frames") or max(fps, round(float(shot["duration"]) * fps)))
        stype = shot.get("type", "hyperframes")
        if args.fallback_pillow and stype == "hyperframes":
            stype = "pillow"

        if stype == "image" and shot.get("src"):
            src_path = (proj / shot["src"]).resolve()
            render_image_kenburns(src_path, out_mp4, width, height, fps, frames, zoom_dir=(1 if idx % 2 == 0 else -1))
            print(f"  [{shot['id']}] image Ken Burns -> {out_mp4.name}")
        elif stype == "video" and shot.get("src"):
            src_path = (proj / shot["src"]).resolve()
            render_video_clip(src_path, out_mp4, width, height, fps, frames)
            print(f"  [{shot['id']}] video clip -> {out_mp4.name}")
        elif stype == "hyperframes":
            ok = render_hyperframes_shot(proj, shot, out_mp4, width, height, fps, meta["style"])
            if ok:
                print(f"  [{shot['id']}] HyperFrames -> {out_mp4.name}")
            else:
                png = shots_dir / f"{shot['id']}.png"
                render_pillow_plate(png, width, height, st, shot)
                render_image_kenburns(png, out_mp4, width, height, fps, frames)
                print(f"  [{shot['id']}] HyperFrames fallback (Pillow) -> {out_mp4.name}")
        else:
            png = shots_dir / f"{shot['id']}.png"
            render_pillow_plate(png, width, height, st, shot)
            render_image_kenburns(png, out_mp4, width, height, fps, frames)
            print(f"  [{shot['id']}] Pillow plate -> {out_mp4.name}")

    print(f"Rendered {len(plan['shots'])} shots to {shots_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
