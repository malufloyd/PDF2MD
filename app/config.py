"""Persists the user's last-used conversion preferences between sessions."""

from __future__ import annotations

import json
from pathlib import Path

from platformdirs import user_data_dir

APP_NAME = "PDF2MD"

DEFAULTS: dict = {
    "output_types": ["ai", "human"],
    "ai_image_mode": "none",
    "human_image_mode": "embed",
    "output_root": None,  # None = default "MD" subfolder inside the source folder
}


def _config_path() -> Path:
    return Path(user_data_dir(APP_NAME)) / "prefs.json"


def load_prefs() -> dict:
    path = _config_path()
    if not path.exists():
        return dict(DEFAULTS)
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return dict(DEFAULTS)
    prefs = dict(DEFAULTS)
    prefs.update({k: v for k, v in data.items() if k in DEFAULTS})
    return prefs


def save_prefs(prefs: dict) -> None:
    path = _config_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    merged = dict(DEFAULTS)
    merged.update({k: v for k, v in prefs.items() if k in DEFAULTS})
    path.write_text(json.dumps(merged, indent=2), encoding="utf-8")
