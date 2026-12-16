#!/usr/bin/env python3
"""Generate edge-tts voiceover (or ingest supplied audio) + faster-whisper word & beat timing."""
from __future__ import annotations

import argparse
import io
import math
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import find_bin, get_style, load_json, run_cmd, save_json  # noqa: E402


def generate_tts(spoken_path: Path, out_mp3: Path, voice: str, rate: str) -> None:
    text = " ".join(ln.strip() for ln in spoken_path.read_text(encoding="utf-8-sig").splitlines() if ln.strip())
    edge_bin = find_bin("edge-tts")
    cmd = (
        [edge_bin] if edge_bin else [sys.executable, "-m", "edge_tts"]
    ) + ["--voice", voice, f"--rate={rate}", "--text", text, "--write-media", str(out_mp3)]
    res = run_cmd(cmd, check=False)
    if res.returncode != 0 or not out_mp3.exists():
        raise RuntimeError(f"edge-tts failed: {res.stderr or res.stdout}")


def normalize_vo(src_audio: Path, out_wav: Path) -> float:
    ffmpeg = find_bin("ffmpeg")
    ffprobe = find_bin("ffprobe")
    if not ffmpeg or not ffprobe:
        raise RuntimeError("ffmpeg and ffprobe are required")

    # Trim dead leading/trailing silence cleanly and standardize to 48kHz mono WAV
    af = (
        "aresample=48000,aformat=channel_layouts=mono,"
        "silenceremove=start_periods=1:start_threshold=-42dB:start_silence=0.1,"
        "areverse,silenceremove=start_periods=1:start_threshold=-42dB:start_silence=0.15,areverse,"
        "adelay=120|120,apad=pad_dur=0.35"
    )
    run_cmd([ffmpeg, "-y", "-i", str(src_audio), "-af", af, "-c:a", "pcm_s16le", str(out_wav)])
    probe = run_cmd([
        ffprobe, "-v", "error", "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1", str(out_wav)
    ])
    return float(probe.stdout.strip())


def load_audio_16k_float32(vo_wav: Path) -> np.ndarray:
    """Decode WAV to 16 kHz mono float32 via ffmpeg so faster-whisper bypasses PyAV."""
    ffmpeg = find_bin("ffmpeg")
    if not ffmpeg:
        raise RuntimeError("ffmpeg not found")
    res = subprocess.run(
        [ffmpeg, "-y", "-i", str(vo_wav), "-ar", "16000", "-ac", "1", "-f", "s16le", "pipe:1"],
        capture_output=True,
        check=True,
    )
    return np.frombuffer(res.stdout, dtype=np.int16).astype(np.float32) / 32768.0


def transcribe_words(vo_wav: Path, model_size: str = "small.en") -> list[dict]:
    from faster_whisper import WhisperModel  # type: ignore

    audio_np = load_audio_16k_float32(vo_wav)
    try:
        model = WhisperModel(model_size, device="cpu", compute_type="int8")
    except Exception:
        model = WhisperModel("base", device="cpu", compute_type="int8")

    segments, _ = model.transcribe(audio_np, word_timestamps=True)
    words: list[dict] = []
    for seg in segments:
        for w in getattr(seg, "words", []) or []:
            tok = (w.word or "").strip()
            if tok:
                words.append({"word": tok, "start": float(w.start), "end": float(w.end)})
    return words


def align_lines_to_words(lines: list[str], words: list[dict], total_dur: float, fps: int = 30) -> list[dict]:
    beats: list[dict] = []
    if not lines:
        return beats

    if not words:
        # Proportional syllable/word fallback if Whisper produces zero words
        counts = [max(1, len(ln.split())) for ln in lines]
        total_w = sum(counts)
        cursor = 0.0
        for idx, (ln, c) in enumerate(zip(lines, counts)):
            dur = total_dur * (c / total_w)
            end = total_dur if idx == len(lines) - 1 else round(cursor + dur, 3)
            frames = max(fps, round((end - cursor) * fps))
            beats.append({
                "index": idx + 1,
                "text": ln,
                "start": round(cursor, 3),
                "end": round(end, 3),
                "duration": round(frames / fps, 3),
                "frames": frames,
            })
            cursor = end
        return beats

    word_counts = [max(1, len(ln.split())) for ln in lines]
    total_script_words = sum(word_counts)
    n_asr = len(words)

    # Monotonic proportional index mapping anchored cleanly to real Whisper word timestamps
    cum = 0
    raw_starts = [0.0]
    for i, c in enumerate(word_counts[:-1]):
        cum += c
        asr_idx = min(n_asr - 1, max(1, round((cum / total_script_words) * n_asr)))
        prev_end = words[asr_idx - 1]["end"]
        next_start = words[asr_idx]["start"]
        boundary = (prev_end + next_start) / 2.0
        raw_starts.append(max(raw_starts[-1] + 0.4, min(total_dur - 0.5, boundary)))
    raw_starts.append(total_dur)

    # Convert to exact frame-aligned beat boundaries so video == audio length
    prev_frame = 0
    total_frames = max(fps, round(total_dur * fps))
    for i, ln in enumerate(lines):
        if i == len(lines) - 1:
            end_frame = total_frames
        else:
            end_frame = max(prev_frame + round(fps * 0.8), round(raw_starts[i + 1] * fps))
            end_frame = min(total_frames - (len(lines) - 1 - i) * round(fps * 0.6), end_frame)
        frames = max(1, end_frame - prev_frame)
        beats.append({
            "index": i + 1,
            "text": ln,
            "start": round(prev_frame / fps, 3),
            "end": round(end_frame / fps, 3),
            "duration": round(frames / fps, 3),
            "frames": frames,
        })
        prev_frame = end_frame
    return beats


def fmt_srt_time(sec: float) -> str:
    ms = int(round(max(0.0, sec) * 1000))
    h, rem = divmod(ms, 3600000)
    m, rem = divmod(rem, 60000)
    s, ms = divmod(rem, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def fmt_ass_time(sec: float) -> str:
    cs = int(round(max(0.0, sec) * 100))
    h, rem = divmod(cs, 360000)
    m, rem = divmod(rem, 6000)
    s, cs = divmod(rem, 100)
    return f"{h:d}:{m:02d}:{s:02d}.{cs:02d}"


def write_subtitles(beats: list[dict], srt_path: Path, ass_path: Path, width: int, height: int, style_id: str) -> None:
    st = get_style(style_id)
    srt_lines = []
    for b in beats:
        srt_lines.append(f"{b['index']}\n{fmt_srt_time(b['start'])} --> {fmt_srt_time(b['end'])}\n{b['text']}\n")
    srt_path.write_text("\n".join(srt_lines), encoding="utf-8")

    # ASS styling tailored to 16:9 or 9:16 safe area
    font = st["body_font"]
    fontsize = 48 if width >= height else 56
    margin_v = 70 if width >= height else 320
    margin_lr = 140 if width >= height else 90
    header = (
        "[Script Info]\n"
        "ScriptType: v4.00+\n"
        f"PlayResX: {width}\n"
        f"PlayResY: {height}\n"
        "WrapStyle: 0\n\n"
        "[V4+ Styles]\n"
        "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, "
        "Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, "
        "Alignment, MarginL, MarginR, MarginV, Encoding\n"
        f"Style: Default,{font},{fontsize},&H00FFFFFF,&H000000FF,&H00121212,&H80000000,"
        f"-1,0,0,0,100,100,0,0,1,3,1,2,{margin_lr},{margin_lr},{margin_v},1\n\n"
        "[Events]\n"
        "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n"
    )
    events = [
        f"Dialogue: 0,{fmt_ass_time(b['start'])},{fmt_ass_time(b['end'])},Default,,0,0,0,,{b['text']}"
        for b in beats
    ]
    ass_path.write_text(header + "\n".join(events) + "\n", encoding="utf-8")


def main() -> int:
    ap = argparse.ArgumentParser(description="Synthesize TTS / ingest VO and align words & beats.")
    ap.add_argument("project_dir")
    ap.add_argument("--input", default="", help="Optional existing voiceover mp3/wav path")
    ap.add_argument("--model", default="small.en", help="faster-whisper model (default: small.en)")
    ap.add_argument("--skip-whisper", action="store_true", help="Skip ASR and align proportionally to audio length")
    args = ap.parse_args()

    proj = Path(args.project_dir).resolve()
    meta = load_json(proj / "project.json")
    spoken_path = proj / "script_spoken.txt"
    lines = [ln.strip() for ln in spoken_path.read_text(encoding="utf-8-sig").splitlines() if ln.strip()]

    raw_audio = Path(args.input).resolve() if args.input else (proj / "audio" / "vo_raw.mp3")
    if not args.input:
        print(f"Generating edge-tts voice ({meta['tts_voice']} @ {meta['tts_rate']})...")
        generate_tts(spoken_path, raw_audio, meta["tts_voice"], meta["tts_rate"])

    vo_wav = proj / "audio" / "vo.wav"
    total_dur = normalize_vo(raw_audio, vo_wav)
    print(f"Voice track normalized: {vo_wav.name} ({total_dur:.2f}s)")

    if args.skip_whisper:
        words = []
        print("Skipping faster-whisper (--skip-whisper); using proportional beat timing.")
    else:
        print(f"Running faster-whisper ({args.model})...")
        words = transcribe_words(vo_wav, args.model)
    save_json(proj / "audio" / "words.json", words)

    beats = align_lines_to_words(lines, words, total_dur, fps=int(meta.get("fps", 30)))
    save_json(proj / "audio" / "beats.json", beats)
    write_subtitles(
        beats,
        proj / "audio" / "captions.srt",
        proj / "audio" / "captions.ass",
        int(meta["width"]),
        int(meta["height"]),
        meta["style"],
    )
    print(f"Aligned {len(beats)} beats ({len(words)} ASR words) -> audio/beats.json, captions.srt, captions.ass")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
