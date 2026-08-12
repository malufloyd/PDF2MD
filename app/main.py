"""Entry point: creates the pywebview window and starts the app.

Run from the project root with `python -m app.main`.
"""

from __future__ import annotations

import sys
from pathlib import Path

import webview

from .api import Api

# PyInstaller extracts bundled data files (see build/pyinstaller.spec) under
# sys._MEIPASS at runtime instead of the source tree's actual layout.
if getattr(sys, "frozen", False):
    BASE_DIR = Path(sys._MEIPASS)  # type: ignore[attr-defined]
else:
    BASE_DIR = Path(__file__).resolve().parent.parent

UI_DIR = BASE_DIR / "ui"


def run() -> None:
    api = Api()
    window = webview.create_window(
        "PDF2MD",
        str(UI_DIR / "index.html"),
        js_api=api,
        width=900,
        height=680,
        min_size=(720, 560),
        background_color="#0a0d0c",
    )
    api.set_window(window)
    webview.start()


if __name__ == "__main__":
    run()
