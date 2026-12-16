#!/usr/bin/env python3
"""Environment & stack readiness check for documentary-studio."""
from __future__ import annotations

import importlib
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import find_bin, load_presets  # noqa: E402


def main() -> int:
    as_json = "--json" in sys.argv

    py_mods = ["PIL", "numpy", "scipy", "faster_whisper", "edge_tts"]
    py_status = {}
    for mod in py_mods:
        try:
            importlib.import_module(mod)
            py_status[mod] = True
        except Exception:
            py_status[mod] = False

    bins = ["ffmpeg", "ffprobe", "edge-tts", "earshot", "node", "npx", "hyperframes"]
    bin_status = {b: find_bin(b) for b in bins}

    keys_present = {
        "GEMINI_API_KEY": bool(os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")),
        "FAL_KEY": bool(os.environ.get("FAL_KEY")),
        "ELEVENLABS_API_KEY": bool(os.environ.get("ELEVENLABS_API_KEY")),
    }

    local_ready = (
        sys.version_info >= (3, 10)
        and all(py_status.values())
        and bool(bin_status["ffmpeg"])
        and bool(bin_status["ffprobe"])
        and bool(bin_status["earshot"])
    )
    hf_ready = bool(bin_status["node"] and (bin_status["hyperframes"] or bin_status["npx"]))

    report = {
        "python_version": sys.version.split()[0],
        "python_modules": py_status,
        "cli_binaries": {k: bool(v) for k, v in bin_status.items()},
        "cli_paths": bin_status,
        "external_keys_present": keys_present,
        "styles_available": sorted(load_presets().keys()),
        "local_stack_ready": local_ready,
        "hyperframes_ready": hf_ready,
    }

    if as_json:
        print(json.dumps(report, indent=2))
    else:
        print("=== Documentary Studio Doctor ===")
        print(f"Python: {report['python_version']}")
        for mod, ok in py_status.items():
            print(f"  py {mod:<16}: {'OK' if ok else 'MISSING'}")
        for b, path in bin_status.items():
            print(f"  cli {b:<15}: {'OK' if path else 'MISSING'}")
        print(f"  HyperFrames track : {'READY' if hf_ready else 'MISSING'}")
        print(f"  Free local stack  : {'READY' if local_ready else 'INCOMPLETE'}")
        print("  External API keys :", ", ".join(f"{k}={'yes' if v else 'no'}" for k, v in keys_present.items()))
        print(f"  Styles loaded     : {len(report['styles_available'])}")

    return 0 if local_ready else 1


if __name__ == "__main__":
    raise SystemExit(main())
