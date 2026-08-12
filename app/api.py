"""The JS-facing API surface, exposed to the UI via pywebview's `js_api`."""

from __future__ import annotations

import json
import subprocess
import sys
import threading
from pathlib import Path

import webview

from . import batch, config, converter

AI_SUFFIX = ".ai.md"
HUMAN_SUFFIX = ".human.md"


class Api:
    def __init__(self) -> None:
        self._window: webview.Window | None = None

    def set_window(self, window: webview.Window) -> None:
        self._window = window

    # -- dialogs (native OS pickers) --------------------------------------

    def pick_file(self) -> str | None:
        result = self._window.create_file_dialog(
            webview.FileDialog.OPEN, file_types=("Arquivos PDF (*.pdf)",)
        )
        return result[0] if result else None

    def pick_folder(self) -> str | None:
        result = self._window.create_file_dialog(webview.FileDialog.FOLDER)
        return result[0] if result else None

    def pick_output_folder(self) -> str | None:
        return self.pick_folder()

    # -- preferences --------------------------------------------------------

    def load_prefs(self) -> dict:
        return config.load_prefs()

    # -- conversion -----------------------------------------------------------

    def start_conversion(self, input_path: str, output_root: str | None, settings: dict) -> None:
        config.save_prefs(settings)
        thread = threading.Thread(
            target=self._run_conversion,
            args=(input_path, output_root, settings),
            daemon=True,
        )
        thread.start()

    def open_output_folder(self, path: str) -> None:
        target = str(Path(path))
        if sys.platform == "darwin":
            subprocess.run(["open", target])
        elif sys.platform == "win32":
            subprocess.run(["explorer", target])
        else:
            subprocess.run(["xdg-open", target])

    # -- internals --------------------------------------------------------------

    def _run_conversion(self, input_path: str, output_root: str | None, settings: dict) -> None:
        source = Path(input_path)
        source_root = source if source.is_dir() else source.parent
        out_root = Path(output_root) if output_root else source_root / "MD"

        output_types = settings.get("output_types", [])
        ai_mode = settings.get("ai_image_mode", "none")
        human_mode = settings.get("human_image_mode", "embed")

        pdfs = batch.find_pdfs(source)
        done, errors = 0, 0

        for pdf in pdfs:
            try:
                out_dir = batch.output_dir_for(pdf, source_root, out_root)
                out_dir.mkdir(parents=True, exist_ok=True)

                if "ai" in output_types:
                    text = converter.convert_ai(pdf, ai_mode, out_dir)
                    batch.output_path_for(pdf, source_root, out_root, AI_SUFFIX).write_text(
                        text, encoding="utf-8"
                    )
                if "human" in output_types:
                    text = converter.convert_human(pdf, human_mode, out_dir)
                    batch.output_path_for(pdf, source_root, out_root, HUMAN_SUFFIX).write_text(
                        text, encoding="utf-8"
                    )
                done += 1
                self._emit("onProgress", str(pdf), "ok", None)
            except Exception as exc:  # noqa: BLE001 - one bad PDF must not stop the batch
                errors += 1
                self._emit("onProgress", str(pdf), "error", str(exc))

        self._emit("onComplete", done, errors, str(out_root))

    def _emit(self, fn_name: str, *args) -> None:
        if self._window is None:
            return
        js_args = ", ".join(json.dumps(arg) for arg in args)
        self._window.evaluate_js(f"{fn_name}({js_args})")
