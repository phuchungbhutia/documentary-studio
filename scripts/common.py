#!/usr/bin/env python3
"""Shared helpers, style preset loading, and binary resolution for documentary-studio."""
from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
from pathlib import Path
from typing import Any

SKILL_ROOT = Path(__file__).resolve().parent.parent
PRESETS_PATH = SKILL_ROOT / "styles" / "presets.json"
TEMPLATES_DIR = SKILL_ROOT / "templates"

ASPECT_DIMS = {
    "16:9": (1920, 1080),
    "9:16": (1080, 1920),
    "1:1": (1080, 1080),
}


def load_presets() -> dict[str, dict[str, Any]]:
    with PRESETS_PATH.open("r", encoding="utf-8") as fh:
        return json.load(fh)


def get_style(style_id: str) -> dict[str, Any]:
    presets = load_presets()
    if style_id not in presets:
        valid = ", ".join(sorted(presets.keys()))
        raise ValueError(f"Unknown style '{style_id}'. Valid styles: {valid}")
    return presets[style_id]


def resolve_dims(aspect: str) -> tuple[int, int]:
    if aspect not in ASPECT_DIMS:
        valid = ", ".join(ASPECT_DIMS.keys())
        raise ValueError(f"Unsupported aspect '{aspect}'. Choose from: {valid}")
    return ASPECT_DIMS[aspect]


def slugify(text: str) -> str:
    slug = re.sub(r"[^a-zA-Z0-9]+", "-", text.strip().lower()).strip("-")
    return slug[:60] or "documentary"


def find_bin(name: str) -> str | None:
    return shutil.which(name)


def run_cmd(
    cmd: list[str],
    cwd: Path | str | None = None,
    env_extra: dict[str, str] | None = None,
    check: bool = True,
) -> subprocess.CompletedProcess[str]:
    env = os.environ.copy()
    if env_extra:
        env.update(env_extra)
    return subprocess.run(
        cmd,
        cwd=str(cwd) if cwd else None,
        env=env,
        text=True,
        capture_output=True,
        encoding="utf-8",
        errors="replace",
        check=check,
    )


def load_json(path: Path) -> Any:
    with path.open("r", encoding="utf-8-sig") as fh:
        return json.load(fh)


def save_json(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as fh:
        json.dump(data, fh, indent=2, ensure_ascii=False)
        fh.write("\n")


def hf_env() -> dict[str, str]:
    return {
        "HYPERFRAMES_NO_TELEMETRY": "1",
        "HYPERFRAMES_SKIP_SKILLS": "1",
        "HYPERFRAMES_NO_UPDATE_CHECK": "1",
    }
