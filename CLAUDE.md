# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this is

PDF2MD converts PDF files to Markdown, one at a time or in batch over a
folder. Each conversion can produce two independent output flavors, chosen
per-run in the UI:

- **AI**: token-lean Markdown for LLM consumption, with 3 image sub-modes
  (`none` / `refs` / `plain`).
- **Human**: Markdown that stays close to the PDF's original formatting,
  with 2 image sub-modes (`embed` / `none`).

The app is Python + [pywebview](https://pywebview.flowrl.com/): a native
window loads local HTML/CSS/JS directly from disk (`file://`, no HTTP
server), and the frontend calls into Python via `window.pywebview.api`
(in-process, not a network call).

## License and distribution

Public repo: https://github.com/malufloyd/PDF2MD. Licensed AGPL-3.0 (see
`LICENSE`) — this is a hard requirement, not a preference: `pymupdf4llm`
(PyMuPDF) is itself AGPL-3.0/commercial dual-licensed, and combining it into
a distributed work requires the whole work to be AGPL-3.0 too, absent a
commercial PyMuPDF license from Artifex. Keep this in mind before adding a
dependency with a stricter or incompatible license, and before suggesting a
different license for this project.

## Commands

Always work inside the venv:

```bash
source .venv/bin/activate          # Windows: .venv\Scripts\Activate.ps1
```

**Run the app** (dev mode — must be run as a module, not `python app/main.py`,
because `app/main.py` uses a relative import):
```bash
python -m app.main
```

**Run tests:**
```bash
python -m pytest tests/ -q
```

**Run a single test:**
```bash
python -m pytest tests/test_converter.py::test_convert_ai_refs_extracts_images_with_relative_link -q
```

**Build the packaged app** (PyInstaller; run on the target OS — no
cross-compiling. Produces `dist/PDF2MD.app` on macOS, `dist/PDF2MD/PDF2MD.exe`
on Windows):
```bash
pyinstaller build/pyinstaller.spec --distpath dist --workpath build/work --noconfirm
```

**Wrap the build into a double-click installer** (run *after* the PyInstaller
build above, on the matching OS — installers are not cross-buildable either):

- macOS — drag-to-Applications `.dmg` (uses native `hdiutil`, no extra deps):
  ```bash
  bash build/make_dmg.sh          # -> dist/PDF2MD.dmg
  ```
- Windows — `PDF2MD-Setup.exe` via [Inno Setup](https://jrsoftware.org/isdl.php)
  (install it, then from the repo root):
  ```powershell
  iscc build\installer.iss        # -> dist\PDF2MD-Setup.exe
  ```
  The `.iss` packages the whole `dist/PDF2MD/` onedir folder; it has been
  written but only exercised on Windows (no Windows env available here).

Neither installer is code-signed (no paid Apple Developer / Windows cert), so
first launch shows Gatekeeper / SmartScreen warnings the user must click past
(macOS: right-click → Open once).

Distributables are published as GitHub Releases (they're too big for git and
`dist/` is gitignored), one asset per OS on the same tag:
```bash
gh release create v1.0.0 dist/PDF2MD.dmg --title "PDF2MD v1.0.0" --notes "..."
gh release upload v1.0.0 dist/PDF2MD-Setup.exe   # add the Windows build later
```
As of the v1.0.0 release only the macOS `.dmg` is attached — the Windows
`PDF2MD-Setup.exe` still needs to be built on a Windows machine and uploaded.

Install deps with `pip install -r requirements-dev.txt` (adds `pytest` and
`pyinstaller` on top of the runtime deps in `requirements.txt`).

## Architecture

```
app/converter.py   PDF -> Markdown, one PDF at a time. convert_ai() / convert_human().
app/batch.py        Pure path logic: find PDFs under a file/folder, mirror source
                     folder structure into the output folder. No I/O side effects
                     beyond the read-only filesystem walk.
app/config.py        Load/save last-used UI preferences as JSON under the OS's
                     per-user data dir (via platformdirs).
app/api.py           The Api class exposed to the frontend as js_api. Owns the
                     pywebview window reference, runs conversions in a background
                     thread, and pushes progress back into the page via
                     window.evaluate_js(...).
app/main.py          Creates the pywebview window, wires Api to it, starts the
                     event loop. Resolves the ui/ folder differently in dev vs.
                     a PyInstaller-frozen build (see below).
ui/index.html        Single-page UI: source picker, output-type checkboxes with
                     conditional image-mode sub-options, progress list. Declares
                     <meta charset="utf-8"> — required, the accented PT-BR copy
                     mojibakes without it under webviews that don't default to UTF-8.
ui/style.css         Dark "emerald premium" theme. Design tokens (colors/spacing/
                     typography) are centralized in a :root block at the top - the
                     intended single entry point for a future visual redesign, kept
                     separate from ui/app.js logic on purpose. @font-face blocks at
                     the very top load the bundled fonts locally (see ui/fonts/).
ui/fonts/            Self-hosted variable woff2 fonts loaded over file:// (offline,
                     no CDN/network): Space Grotesk (display/wordmark), Inter (body),
                     JetBrains Mono (labels/paths/progress). All SIL OFL-1.1 (see
                     OFL.txt / ATTRIBUTION.md) — OFL is AGPL-compatible. Bundled
                     automatically: pyinstaller.spec collects the whole ui/ folder.
ui/app.js            Talks to window.pywebview.api.*; defines window.onProgress
                     and window.onComplete, which app/api.py calls into via
                     evaluate_js as each file finishes. Progress rows are built
                     with textContent, never innerHTML: filenames come from disk
                     and are untrusted (a PDF named `x<img onerror=...>.pdf` would
                     otherwise run JS with access to window.pywebview.api). Basenames
                     are split on both / and \ so they render right on Windows.
```

The panel's vertical spacing is deliberately tuned so the whole form fits
inside the window (`app/main.py` sets height=720) without a vertical
scrollbar. If you add fields or grow the copy, re-check the fit rather than
just letting it scroll.

### Conversion flow

`Api.start_conversion()` (called from JS) spawns a background thread running
`Api._run_conversion()`, which is the actual pipeline and is the easiest entry
point for testing/exercising the whole thing headlessly (see
`tests/test_api.py` — it monkeypatches `Api._emit` and calls
`_run_conversion` directly, no real pywebview window needed):

1. `batch.find_pdfs(source)` — recurses if `source` is a folder, or returns a
   1-item list if it's a single PDF. When the UI passes no explicit output
   folder, `_run_conversion` defaults `out_root` to `<source_root>/MD` — i.e.
   an `MD` subfolder *inside* the source folder (for a single-file source,
   the PDF's parent folder), not a sibling. The UI copy must say "na pasta de
   origem", never "ao lado".
2. For each PDF: `batch.output_dir_for(...)` gives the mirrored output
   folder; `convert_ai`/`convert_human` from `converter.py` run based on
   which output types were checked; results are written as
   `<stem>.ai.md` / `<stem>.human.md`.
3. Per-file success/failure is reported via `Api._emit("onProgress", ...)` —
   one bad PDF (corrupt, password-protected) does not abort the batch.
4. `Api._emit("onComplete", done, errors, output_root)` at the end.

### Conversion internals worth knowing before touching `converter.py`

- **The ML layout engine is deliberately disabled.** `pymupdf4llm` auto-uses
  an optional ONNX-based layout engine (`pymupdf.layout`) by default, which
  pulls in onnxruntime + ~100MB of model weights and needs extra
  PyInstaller data-file wiring for resource files it doesn't otherwise
  collect. `converter.py` calls `pymupdf4llm.use_layout(False)` at import
  time to force the classic heuristic path everywhere (dev and frozen), and
  `build/pyinstaller.spec` excludes `pymupdf.layout` from the bundle to
  match. `onnxruntime` itself still has to stay bundled — a different
  pymupdf4llm module imports it unconditionally regardless of the layout
  engine setting.
- **Table detection needs real ruling lines.** With the layout engine off,
  pymupdf4llm's default `table_strategy="lines_strict"` only recognizes a
  table if the PDF actually draws grid lines — text merely aligned into
  columns won't be detected. `tests/conftest.py`'s `table_pdf` fixture
  draws an actual bordered grid for this reason; don't revert it to
  position-only text if editing that fixture.
- **Image links must be relativized carefully.** `pymupdf4llm.to_markdown`
  embeds whatever absolute `image_path` you pass it verbatim into the
  Markdown. `_relativize_image_links()` resolves both the link and the
  output dir with `Path.resolve()` before computing `os.path.relpath` —
  don't switch this back to a naive string replace: macOS routes `/tmp`
  through the `/private` symlink, and pymupdf4llm resolves symlinks
  internally, so an unresolved-vs-resolved mismatch silently produces a
  mangled link (this was a real bug, caught by `tests/test_converter.py`'s
  `_image_link()`-based assertions, which check the link actually resolves
  to the real file — not just "no absolute path substring present").
- **`app/batch.py`'s `output_path_for`/`output_dir_for` take `source_root`
  as a folder, always** — for a single-file conversion pass the PDF's
  *parent* folder, not the PDF path itself. This was changed from an
  earlier `.is_file()`-based branch specifically to keep the function pure
  (no filesystem checks), since callers already know which mode they're in.

### PyInstaller packaging notes

- `run_app.py` (project root) is the actual PyInstaller entry point, not
  `app/main.py` directly — `app/main.py` uses a relative import
  (`from .api import Api`) that only resolves correctly when imported as
  part of the `app` package.
- `app/main.py` resolves the `ui/` folder differently depending on whether
  it's frozen (`sys.frozen` set by PyInstaller's bootloader) — under
  PyInstaller, `sys._MEIPASS` points wherever the bootloader actually
  extracted/placed bundled data (`_internal/` in a onedir build,
  `Contents/Resources/` inside a macOS `.app`); in dev it's the repo root.
  Don't hardcode either location.
- The Windows build path is written to work (same spec, same code) but has
  only actually been run and verified on macOS — there's no Windows
  environment available to test against here.
