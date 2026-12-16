#!/usr/bin/env python3
"""Generate style-matched SFX via Earshot CLI and synthesize an ambient underscore bed."""
from __future__ import annotations

import argparse
import shutil
import sys
import wave
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import find_bin, get_style, load_json, run_cmd, save_json  # noqa: E402


SCALES = {
    "dark": [50, 53, 57, 56, 53, 50, 48, 53],
    "curious": [57, 60, 64, 62, 59, 60, 64, 67],
    "hopeful": [60, 64, 67, 69, 67, 64, 62, 64],
    "ink": [62, 64, 67, 69, 71, 74, 69, 67],
}

CHORDS = {
    "dark": [[38, 45, 50], [34, 41, 46], [36, 43, 48], [37, 44, 49]],
    "curious": [[45, 52, 57], [41, 48, 53], [43, 50, 55], [40, 47, 52]],
    "hopeful": [[48, 55, 60], [45, 52, 57], [41, 48, 53], [43, 50, 55]],
    "ink": [[38, 45, 50], [38, 45, 50], [34, 41, 46], [36, 43, 48]],
}


def midi_to_hz(midi: int) -> float:
    return 440.0 * (2.0 ** ((midi - 69) / 12.0))


def build_ambient_bed(out_wav: Path, duration: float, mood: str = "curious", bpm: float = 92.0) -> None:
    sr = 48000
    dur = max(2.0, duration + 0.5)
    n = int(sr * dur)
    x = np.zeros(n, dtype=np.float64)

    chords = CHORDS.get(mood, CHORDS["curious"])
    scale = SCALES.get(mood, SCALES["curious"])
    beat = 60.0 / max(50.0, bpm)
    bar = beat * 4.0

    num_bars = int(dur / bar) + 1
    for b in range(num_bars):
        start_s = b * bar
        seg_len = int(min(bar * 1.15, dur - start_s) * sr)
        if seg_len <= 0:
            break
        tt = np.arange(seg_len) / sr
        env = np.clip(tt / 0.6, 0.0, 1.0) * np.clip((bar * 1.15 - tt) / 0.7, 0.0, 1.0)
        sig = np.zeros(seg_len, dtype=np.float64)
        for m in chords[b % len(chords)]:
            f = midi_to_hz(m)
            sig += np.sin(2 * np.pi * f * tt) + 0.35 * np.sin(2 * np.pi * (f * 1.003) * tt)
        idx = int(start_s * sr)
        x[idx : idx + seg_len] += 0.045 * sig * env

        # Soft plucked pulse on beat 1 and 3
        for sub in (0.0, 2.0 * beat):
            p_start = start_s + sub
            if p_start >= dur - 0.1:
                break
            p_len = int(min(0.85, dur - p_start) * sr)
            pt = np.arange(p_len) / sr
            pf = midi_to_hz(scale[(b * 2 + int(sub > 0)) % len(scale)])
            penv = np.exp(-pt * 5.2) * np.clip(pt / 0.012, 0.0, 1.0)
            psig = np.sin(2 * np.pi * pf * pt) + 0.25 * np.sin(4 * np.pi * pf * pt)
            p_idx = int(p_start * sr)
            x[p_idx : p_idx + p_len] += 0.04 * psig * penv

    # Master fade in/out & soft limiter
    fade_n = min(n // 4, int(0.8 * sr))
    x[:fade_n] *= np.linspace(0.0, 1.0, fade_n)
    x[-fade_n:] *= np.linspace(1.0, 0.0, fade_n)
    x = np.tanh(x * 0.9) * 0.65

    pcm = (np.clip(x, -0.99, 0.99) * 32767.0).astype(np.int16)
    stereo = np.column_stack([pcm, pcm])
    out_wav.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(out_wav), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(stereo.tobytes())


def generate_earshot_sfx(proj: Path, style: dict) -> list[Path]:
    sfx_dir = proj / "assets" / "sfx"
    sfx_dir.mkdir(parents=True, exist_ok=True)
    items = style.get("earshot_sfx", [])
    if not items:
        return []

    earshot_bin = find_bin("earshot")
    if earshot_bin:
        spec = {"sounds": [{"name": it["name"], "want": it["want"]} for it in items]}
        spec_path = sfx_dir / "sfx_spec.json"
        save_json(spec_path, spec)
        res = run_cmd([earshot_bin, "make", "--spec", str(spec_path), "-o", str(sfx_dir)], check=False)
        print(res.stdout.strip())
        if res.returncode == 0:
            files = sorted(sfx_dir.glob("*.wav"))
            if files:
                return files
        print(f"Warning: earshot make failed ({res.stderr.strip()}); falling back to synth SFX.")

    # Graceful fallback if earshot CLI fails or isn't installed
    fallback_paths: list[Path] = []
    sr = 48000
    for idx, it in enumerate(items):
        p = sfx_dir / f"{it['name']}.wav"
        t = np.arange(int(0.28 * sr)) / sr
        freq = 160.0 + idx * 90.0
        sig = np.sin(2 * np.pi * freq * t * np.exp(-t * 3.0)) * np.exp(-t * 14.0) * 0.35
        pcm = (np.clip(sig, -0.99, 0.99) * 32767.0).astype(np.int16)
        with wave.open(str(p), "wb") as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)
            wf.setframerate(sr)
            wf.writeframes(pcm.tobytes())
        fallback_paths.append(p)
    return fallback_paths


def main() -> int:
    ap = argparse.ArgumentParser(description="Build Earshot SFX kit + ambient music bed.")
    ap.add_argument("project_dir")
    ap.add_argument("--music", default="", help="Optional supplied music file to use instead of synth bed")
    args = ap.parse_args()

    proj = Path(args.project_dir).resolve()
    meta = load_json(proj / "project.json")
    st = get_style(meta["style"])
    beats = load_json(proj / "audio" / "beats.json")
    total_dur = max((b["end"] for b in beats), default=10.0)

    sfx_files = generate_earshot_sfx(proj, st)
    sfx_events = []
    if sfx_files and beats:
        # Place subtle style SFX at beat transitions (skip beat 0 cut unless >1 beat, space >= 2.5s)
        last_t = -10.0
        for idx, b in enumerate(beats):
            t = float(b["start"])
            if idx == 0 or (t - last_t >= 2.8 and idx % 2 == 1):
                chosen = sfx_files[idx % len(sfx_files)]
                sfx_events.append({
                    "beat": b["index"],
                    "time": round(t, 3),
                    "file": str(chosen.relative_to(proj).as_posix()),
                    "gain": 0.32,
                })
                last_t = t
    save_json(proj / "audio" / "sfx_events.json", sfx_events)

    bed_wav = proj / "audio" / "bed.wav"
    if args.music:
        src_music = Path(args.music).resolve()
        ffmpeg = find_bin("ffmpeg")
        if ffmpeg and src_music.suffix.lower() != ".wav":
            run_cmd([ffmpeg, "-y", "-i", str(src_music), "-ar", "48000", "-ac", "2", str(bed_wav)])
        else:
            shutil.copy2(src_music, bed_wav)
    else:
        build_ambient_bed(bed_wav, total_dur, mood=st.get("bed_mood", "curious"), bpm=float(st.get("bpm", 92)))

    print(f"Sound ready: {len(sfx_files)} SFX files, {len(sfx_events)} timed cues, bed -> {bed_wav.name}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
