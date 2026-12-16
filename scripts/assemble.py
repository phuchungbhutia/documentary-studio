#!/usr/bin/env python3
"""Assemble shot clips, narration, Earshot SFX cues, ducked BGM, and captions via FFmpeg."""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import find_bin, get_style, load_json, run_cmd  # noqa: E402


def write_publish_pack(proj: Path, meta: dict, beats: list[dict], st: dict, final_mp4: Path) -> Path:
    slug = meta["slug"]
    style_id = meta["style"]
    topic = meta["topic"]
    aspect = meta["aspect"]
    is_vertical = aspect == "9:16"
    pack_path = proj / f"publish-{slug}.md"

    hook = (beats[0]["text"] if beats else f"The true story of {topic}.").lstrip("\ufeff")
    takeaway = (beats[-1]["text"] if len(beats) > 1 else hook).lstrip("\ufeff")
    chapters = "\n".join(
        f"- {int(b['start'] // 60):02d}:{int(b['start'] % 60):02d} — {b['text'].lstrip(chr(0xfeff))}"
        for b in beats[:15]
    )

    research_file = proj / "research.md"
    sources_block = (
        research_file.read_text(encoding="utf-8-sig").strip()
        if research_file.is_file()
        else "- Add verified factual references & archive image credits here before publishing."
    )

    style_tag = style_id.replace("-", "")
    yt_hashtags = [f"#{style_tag}", "#documentary", "#truestory", "#history"]
    if is_vertical:
        yt_hashtags.insert(0, "#shorts")

    fb_hashtags = [f"#{style_tag}", "#Documentary", "#TrueStory", "#HistoryFacts", "#Storytelling"]
    ig_hashtags = [
        "#shorts" if is_vertical else "#minidocumentary",
        f"#{style_tag}",
        "#documentary",
        "#truestory",
        "#historyfacts",
        "#storytime",
        "#educational",
        "#didyouknow",
        "#learnontiktok",
        "#reels" if is_vertical else "#instavideo",
        "#historylovers",
        "#visualstorytelling",
    ]
    yt_tags = [
        topic,
        meta["style"],
        st["label"],
        "documentary",
        "true story",
        "mini documentary",
        "kid friendly history",
        "explainer",
        "verified facts",
    ]

    md = (
        f"# Publish Pack — {topic}\n\n"
        f"- **Output File:** `{final_mp4.name}`\n"
        f"- **Style:** `{style_id}` ({st['label']})\n"
        f"- **Format:** `{aspect}` ({meta['width']}x{meta['height']})\n\n"
        f"---\n\n"
        f"## YouTube ({'Shorts' if is_vertical else 'Long-Form / Standard'})\n\n"
        f"### Title Options\n"
        f"1. {topic[:60]}\n"
        f"2. The True Story: {topic[:44]}\n"
        f"3. How It Happened: {topic[:42]}\n\n"
        f"### Short Description (Above the Fold)\n"
        f"{hook} Discover the true story behind {topic} in simple words.\n\n"
        f"### Full Description\n"
        f"{hook} {takeaway}\n\n"
        f"**Chapters:**\n{chapters}\n\n"
        f"**Hashtags:**\n{' '.join(yt_hashtags)}\n\n"
        f"**Upload Tags (comma-separated):**\n`{', '.join(yt_tags)}`\n\n"
        f"---\n\n"
        f"## Facebook ({'Reels' if is_vertical else 'Feed Video'})\n\n"
        f"### Caption\n"
        f"{hook}\n\n"
        f"Here is the true story of {topic} explained simply.\n"
        f"What surprised you most about this moment? Tell us in the comments.\n\n"
        f"**Hashtags:**\n{' '.join(fb_hashtags)}\n\n"
        f"---\n\n"
        f"## Instagram ({'Reels' if is_vertical else 'Video Post'})\n\n"
        f"### Caption\n"
        f"{hook[:125]}\n\n"
        f"{takeaway}\n"
        f"Save this story for later or share it with a friend.\n\n"
        f"**Hashtags:**\n{' '.join(ig_hashtags)}\n\n"
        f"---\n\n"
        f"## Credits & Sources\n"
        f"- **Narration:** AI TTS (`{meta['tts_voice']}`)\n"
        f"- **Visuals & Audio:** Documentary Studio ({st['label']} · HyperFrames / FFmpeg / Earshot)\n\n"
        f"### Factual Sources\n{sources_block}\n"
    )
    pack_path.write_text(md, encoding="utf-8")
    return pack_path


def main() -> int:
    ap = argparse.ArgumentParser(description="Assemble final mastered documentary MP4 + publish pack.")
    ap.add_argument("project_dir")
    ap.add_argument("--captions", action="store_true", help="Burn audio/captions.ass subtitles onto video")
    ap.add_argument("--lufs", type=float, default=-14.0, help="Target integrated loudness (default: -14.0)")
    args = ap.parse_args()

    ffmpeg = find_bin("ffmpeg")
    if not ffmpeg:
        raise RuntimeError("ffmpeg not found on PATH")

    proj = Path(args.project_dir).resolve()
    meta = load_json(proj / "project.json")
    st = get_style(meta["style"])
    plan = load_json(proj / "shots.json")
    beats = load_json(proj / "audio" / "beats.json")
    sfx_events = load_json(proj / "audio" / "sfx_events.json") if (proj / "audio" / "sfx_events.json").exists() else []

    shots_dir = proj / "render" / "shots"
    concat_txt = proj / "render" / "concat.txt"
    shot_lines = []
    for shot in plan["shots"]:
        mp4 = shots_dir / f"{shot['id']}.mp4"
        if not mp4.exists():
            raise FileNotFoundError(f"Missing rendered shot: {mp4}")
        # FFmpeg concat list with forward slashes escaped cleanly
        escaped = mp4.as_posix().replace("'", "'\\''")
        shot_lines.append(f"file '{escaped}'")
    concat_txt.write_text("\n".join(shot_lines) + "\n", encoding="utf-8")

    # 1. Concat normalized video stream
    silent_mp4 = proj / "render" / "_video_silent.mp4"
    vf_args = []
    if args.captions and (proj / "audio" / "captions.ass").exists():
        # Copy captions into render dir to pass simple relative filename (avoids Windows C:\ colon escaping issues)
        ass_copy = proj / "render" / "captions.ass"
        ass_copy.write_text((proj / "audio" / "captions.ass").read_text(encoding="utf-8"), encoding="utf-8")
        vf_args = ["-vf", "ass=captions.ass"]

    run_cmd([
        ffmpeg, "-y", "-f", "concat", "-safe", "0", "-i", str(concat_txt),
        *vf_args,
        "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p", "-an",
        str(silent_mp4),
    ], cwd=proj / "render")

    # 2. Mix VO + ducked BGM + delayed SFX cues -> loudnorm
    vo_wav = proj / "audio" / "vo.wav"
    bed_wav = proj / "audio" / "bed.wav"
    mix_wav = proj / "render" / "master_audio.wav"

    cmd = [ffmpeg, "-y", "-i", str(vo_wav), "-i", str(bed_wav)]
    filter_parts = [
        "[0:a]aresample=48000,aformat=channel_layouts=stereo,asplit=2[vo_sc][vo_main]",
        "[1:a]aresample=48000,aformat=channel_layouts=stereo,volume=0.22[bed_in]",
        "[bed_in][vo_sc]sidechaincompress=threshold=0.03:ratio=6:attack=15:release=250[bed_ducked]",
    ]

    mix_labels = ["[vo_main]", "[bed_ducked]"]
    valid_sfx = [ev for ev in sfx_events if (proj / ev["file"]).exists()]
    for i, ev in enumerate(valid_sfx):
        cmd.extend(["-i", str((proj / ev["file"]).resolve())])
        in_idx = 2 + i
        delay_ms = max(0, int(round(float(ev["time"]) * 1000)))
        gain = float(ev.get("gain", 0.30))
        lbl = f"[sfx{i}]"
        filter_parts.append(
            f"[{in_idx}:a]aresample=48000,aformat=channel_layouts=stereo,volume={gain:.2f},"
            f"adelay={delay_ms}|{delay_ms}{lbl}"
        )
        mix_labels.append(lbl)

    amix_str = "".join(mix_labels)
    filter_parts.append(
        f"{amix_str}amix=inputs={len(mix_labels)}:normalize=0:duration=first,"
        f"loudnorm=I={args.lufs}:TP=-1.5:LRA=11[master]"
    )
    cmd.extend(["-filter_complex", ";".join(filter_parts), "-map", "[master]", "-c:a", "pcm_s16le", str(mix_wav)])
    run_cmd(cmd)

    # 3. Mux final deliverable MP4
    final_mp4 = proj / "render" / f"{meta['slug']}_final.mp4"
    run_cmd([
        ffmpeg, "-y",
        "-i", str(silent_mp4),
        "-i", str(mix_wav),
        "-map", "0:v:0", "-map", "1:a:0",
        "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
        "-shortest", "-movflags", "+faststart",
        str(final_mp4),
    ])

    pack = write_publish_pack(proj, meta, beats, st, final_mp4)
    print(f"Final MP4   : {final_mp4}")
    print(f"Publish Pack: {pack}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
