# -*- mode: python ; coding: utf-8 -*-
"""PyInstaller build spec, shared by macOS and Windows.

    pyinstaller build/pyinstaller.spec --distpath dist --workpath build/work

Produces a onedir build; on macOS it's additionally wrapped into a .app
bundle. Run on each target OS to get that OS's build (PyInstaller does not
cross-compile).
"""

import sys
from pathlib import Path

project_root = Path(SPECPATH).resolve().parent  # noqa: F821 - injected by PyInstaller

a = Analysis(  # noqa: F821
    [str(project_root / "run_app.py")],
    pathex=[str(project_root)],
    binaries=[],
    datas=[(str(project_root / "ui"), "ui")],
    hiddenimports=[
        "pymupdf4llm",
        "pymupdf4llm.helpers",
        "pymupdf4llm.helpers.pymupdf_rag",
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    # pymupdf4llm auto-detects pymupdf.layout (an optional ONNX-based layout
    # engine) and falls back to its classic heuristic path when it's absent.
    # Excluding it drops its model-weight resource files, which PyInstaller
    # doesn't collect and which the converter doesn't use anyway (see
    # app/converter.py's pymupdf4llm.use_layout(False)). Note: onnxruntime
    # itself must stay - pymupdf4llm's OCR helper module imports it
    # unconditionally at package load time, layout engine or not.
    excludes=["pymupdf.layout"],
    noarchive=False,
)
pyz = PYZ(a.pure, a.zipped_data)  # noqa: F821

exe = EXE(  # noqa: F821
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name="PDF2MD",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    console=False,
    argv_emulation=False,
)

coll = COLLECT(  # noqa: F821
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=False,
    name="PDF2MD",
)

if sys.platform == "darwin":
    app = BUNDLE(  # noqa: F821
        coll,
        name="PDF2MD.app",
        icon=None,
        bundle_identifier="com.pdf2md.app",
    )
