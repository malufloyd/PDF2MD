"""Discovers PDFs under a file or folder and maps them to output paths that
mirror the source folder structure.
"""

from __future__ import annotations

from pathlib import Path


def find_pdfs(root: Path) -> list[Path]:
    """Returns every PDF under `root`. If `root` is itself a PDF file, returns
    just that file. Recurses into subfolders.
    """
    root = Path(root)
    if root.is_file():
        return [root] if root.suffix.lower() == ".pdf" else []
    return sorted(p for p in root.rglob("*.pdf") if p.is_file())


def output_dir_for(pdf_path: Path, source_root: Path, output_root: Path) -> Path:
    """The output folder a given PDF's Markdown/assets should land in,
    mirroring the folder structure between `source_root` and `output_root`.

    `source_root` is the folder PDFs were discovered under (for a
    single-file conversion, pass the PDF's parent folder).
    """
    pdf_path, source_root, output_root = Path(pdf_path), Path(source_root), Path(output_root)
    relative_parent = pdf_path.parent.relative_to(source_root)
    return output_root / relative_parent


def output_path_for(pdf_path: Path, source_root: Path, output_root: Path, suffix: str) -> Path:
    """Maps a source PDF to its output Markdown path (see `output_dir_for`).

    `suffix` is appended to the PDF's stem, e.g. ".ai.md" -> "report.ai.md".
    """
    pdf_path = Path(pdf_path)
    return output_dir_for(pdf_path, source_root, output_root) / f"{pdf_path.stem}{suffix}"
