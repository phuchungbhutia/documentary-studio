#!/usr/bin/env python3
"""Automated + visual contact-sheet QA verifier for Documentary Studio."""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import find_bin, load_json, run_cmd, save_json  # noqa: E402


def probe_video(ffprobe: str, mp4: Path) -> dict:
    res = run_cmd([
        ffprobe, "-v", "error", "-show_format", "-show_streams", "-of", "json", str(mp4)
    ])
    data = json.loads(res.stdout)
    v_stream = next((s for s in data.get("streams", []) if s.get("codec_type") == "video"), None)
    a_stream = next((s for s in data.get("streams", []) if s.get("codec_type") == "audio"), None)
    v_dur = float(v_stream.get("duration") or data["format"]["duration"]) if v_stream else 0.0
    a_dur = float(a_stream.get("duration") or data["format"]["duration"]) if a_stream else 0.0
    return {
        "has_video": bool(v_stream),
        "has_audio": bool(a_stream),
        "width": int(v_stream["width"]) if v_stream else 0,
        "height": int(v_stream["height"]) if v_stream else 0,
        "pix_fmt": v_stream.get("pix_fmt") if v_stream else "",
        "video_codec": v_stream.get("codec_name") if v_stream else "",
        "audio_codec": a_stream.get("codec_name") if a_stream else "",
        "video_duration": round(v_dur, 3),
        "audio_duration": round(a_dur, 3),
        "av_drift_sec": round(abs(v_dur - a_dur), 3),
    }


def check_audio_loudness(ffmpeg: str, mp4: Path) -> dict:
    res = run_cmd([
        ffmpeg, "-i", str(mp4), "-af", "ebur128=peak=true", "-f", "null", "-"
    ], check=False)
    stderr = res.stderr
    i_matches = re.findall(r"I:\s*(-?\d+\.\d+)\s*LUFS", stderr)
    tp_matches = re.findall(r"Peak:\s*(-?\d+\.\d+)\s*dBFS", stderr)
    return {
        "integrated_lufs": float(i_matches[-1]) if i_matches else None,
        "true_peak_dbfs": float(tp_matches[-1]) if tp_matches else None,
    }


def scan_black_freeze(ffmpeg: str, mp4: Path) -> dict:
    b_res = run_cmd([ffmpeg, "-i", str(mp4), "-vf", "blackdetect=d=0.4:pix_th=0.08", "-an", "-f", "null", "-"], check=False)
    black_hits = re.findall(r"black_start:([\d.]+)\s+black_end:([\d.]+)", b_res.stderr)
    return {"black_segments": [{"start": float(s), "end": float(e)} for s, e in black_hits]}


def build_contact_sheet(ffmpeg: str, mp4: Path, out_sheet: Path, duration: float, cols: int = 3) -> int:
    tmp_dir = out_sheet.parent / "_qa_frames"
    tmp_dir.mkdir(parents=True, exist_ok=True)
    for old in tmp_dir.glob("frame_*.jpg"):
        old.unlink()

    num_tiles = max(3, min(12, int(round(duration / 1.5)) or 4))
    times = [round(0.2 + (max(0.4, duration - 0.4) * i / max(1, num_tiles - 1)), 2) for i in range(num_tiles)]
    thumbs: list[tuple[float, Image.Image]] = []
    for i, t in enumerate(times):
        img_p = tmp_dir / f"frame_{i:02d}.jpg"
        run_cmd([ffmpeg, "-y", "-ss", str(t), "-i", str(mp4), "-frames:v", "1", "-q:v", "3", str(img_p)], check=False)
        if img_p.exists():
            im = Image.open(img_p).convert("RGB")
            im.thumbnail((480, 480))
            thumbs.append((t, im))

    if not thumbs:
        return 0

    tw, th = thumbs[0][1].size
    rows = (len(thumbs) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * tw, rows * th), (18, 18, 22))
    draw = ImageDraw.Draw(sheet)
    for idx, (t, im) in enumerate(thumbs):
        r, c = divmod(idx, cols)
        x, y = c * tw, r * th
        sheet.paste(im, (x, y))
        draw.rectangle([x + 6, y + 6, x + 96, y + 28], fill=(0, 0, 0))
        draw.text((x + 12, y + 10), f"{t:.2f}s", fill=(255, 255, 255))

    sheet.save(out_sheet, quality=92)
    return len(thumbs)


def main() -> int:
    ap = argparse.ArgumentParser(description="Verify rendered MP4 quality, sync, loudness, and generate contact sheet.")
    ap.add_argument("project_dir")
    ap.add_argument("--video", default="", help="Optional specific MP4 path (defaults to <slug>_final.mp4)")
    args = ap.parse_args()

    ffmpeg = find_bin("ffmpeg")
    ffprobe = find_bin("ffprobe")
    if not ffmpeg or not ffprobe:
        raise RuntimeError("ffmpeg and ffprobe required")

    proj = Path(args.project_dir).resolve()
    meta = load_json(proj / "project.json")
    mp4 = Path(args.video).resolve() if args.video else (proj / "render" / f"{meta['slug']}_final.mp4")
    if not mp4.exists():
        raise FileNotFoundError(f"Final MP4 not found: {mp4}")

    probe = probe_video(ffprobe, mp4)
    loudness = check_audio_loudness(ffmpeg, mp4)
    black_scan = scan_black_freeze(ffmpeg, mp4)

    sheet_path = proj / "render" / "qa_contact_sheet.jpg"
    tiles = build_contact_sheet(ffmpeg, mp4, sheet_path, probe["video_duration"])

    earshot_measure = "skipped"
    earshot_bin = find_bin("earshot")
    if earshot_bin:
        m_res = run_cmd([earshot_bin, "measure", str(mp4), "--json"], check=False)
        if m_res.returncode == 0:
            earshot_measure = "ok"

    expected_size = os.environ.get("EXPECTED_SIZE", f"{meta['width']}x{meta['height']}")
    exp_w, exp_h = (int(v) for v in expected_size.lower().split("x", 1))
    max_drift = float(os.environ.get("DOC_MAX_AV_DRIFT", "0.35"))
    lufs_min = float(os.environ.get("DOC_LUFS_MIN", "-16.5"))
    lufs_max = float(os.environ.get("DOC_LUFS_MAX", "-11.5"))

    lufs = loudness["integrated_lufs"]
    passed = (
        probe["has_video"]
        and probe["has_audio"]
        and probe["width"] == exp_w
        and probe["height"] == exp_h
        and probe["av_drift_sec"] <= max_drift
        and len(black_scan["black_segments"]) == 0
        and tiles > 0
        and (lufs is None or lufs_min <= lufs <= lufs_max)
    )

    report = {
        "passed": passed,
        "video": str(mp4),
        "probe": probe,
        "loudness": loudness,
        "black_scan": black_scan,
        "contact_sheet": str(sheet_path),
        "contact_sheet_tiles": tiles,
        "earshot_measure": earshot_measure,
    }
    save_json(proj / "render" / "qa_report.json", report)
    print(json.dumps(report, indent=2))
    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
