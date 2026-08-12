"""PDF -> Markdown conversion: an "AI" profile (token-lean) and a "Human" profile
(faithful to the original formatting), each with a few image-handling sub-modes.
"""

from __future__ import annotations

import os
import re
from pathlib import Path

import pymupdf4llm

# The optional ONNX-based layout engine pulls in onnxruntime + model weights
# (~100MB) and needs extra PyInstaller data-file wiring for little quality
# gain here. Stick to pymupdf4llm's classic heuristic path to keep the app
# genuinely lightweight and its packaging simple.
pymupdf4llm.use_layout(False)

AI_IMAGE_MODES = ("none", "refs", "plain")
HUMAN_IMAGE_MODES = ("embed", "none")

_BLANK_LINES_RE = re.compile(r"\n{3,}")
_TABLE_ROW_RE = re.compile(r"^\|.*\|\s*$")
_TABLE_SEPARATOR_RE = re.compile(r"^\|[\s:|-]+\|\s*$")
_IMAGE_LINK_RE = re.compile(r"(!\[[^\]]*\]\()([^)]+)(\))")


def convert_ai(pdf_path: Path, image_mode: str, output_dir: Path) -> str:
    """Convert `pdf_path` to a token-lean Markdown string.

    image_mode:
      - "none":  tables kept as Markdown, images dropped.
      - "refs":  tables kept as Markdown, images extracted to disk and linked.
      - "plain": flowing text only - no tables, no images.
    """
    if image_mode not in AI_IMAGE_MODES:
        raise ValueError(f"invalid AI image_mode: {image_mode!r}")

    if image_mode == "refs":
        image_dir = _assets_dir(pdf_path, output_dir)
        image_dir.mkdir(parents=True, exist_ok=True)
        text = pymupdf4llm.to_markdown(
            str(pdf_path), write_images=True, image_path=str(image_dir)
        )
        text = _relativize_image_links(text, output_dir)
    else:
        text = pymupdf4llm.to_markdown(str(pdf_path), ignore_images=True)

    if image_mode == "plain":
        text = _flatten_tables(text)

    return _tidy_whitespace(text)


def convert_human(pdf_path: Path, image_mode: str, output_dir: Path) -> str:
    """Convert `pdf_path` to a Markdown string that stays close to the PDF's
    original formatting (headings, emphasis, lists, tables).

    image_mode:
      - "embed": images extracted to disk and referenced at their original position.
      - "none":  text and tables only, no images.
    """
    if image_mode not in HUMAN_IMAGE_MODES:
        raise ValueError(f"invalid Human image_mode: {image_mode!r}")

    if image_mode == "embed":
        image_dir = _assets_dir(pdf_path, output_dir)
        image_dir.mkdir(parents=True, exist_ok=True)
        text = pymupdf4llm.to_markdown(
            str(pdf_path), write_images=True, image_path=str(image_dir)
        )
        text = _relativize_image_links(text, output_dir)
    else:
        text = pymupdf4llm.to_markdown(str(pdf_path), ignore_images=True)

    return text


def _assets_dir(pdf_path: Path, output_dir: Path) -> Path:
    return output_dir / "assets" / pdf_path.stem


def _relativize_image_links(text: str, output_dir: Path) -> str:
    """Rewrites absolute image links pymupdf4llm emitted into paths relative
    to `output_dir` (the folder the .md file itself will be written to).

    Paths are resolved before comparing since macOS routes /tmp through the
    /private symlink, and pymupdf4llm resolves paths internally - a naive
    string match against the unresolved output_dir would silently mismatch.
    """
    output_dir = output_dir.resolve()

    def _replace(match: re.Match) -> str:
        link = Path(match.group(2))
        if not link.is_absolute():
            return match.group(0)
        relative = os.path.relpath(link.resolve(), output_dir)
        return f"{match.group(1)}{relative}{match.group(3)}"

    return _IMAGE_LINK_RE.sub(_replace, text)


def _tidy_whitespace(text: str) -> str:
    lines = [line.rstrip() for line in text.split("\n")]
    text = "\n".join(lines)
    return _BLANK_LINES_RE.sub("\n\n", text).strip() + "\n"


def _flatten_tables(text: str) -> str:
    out_lines: list[str] = []
    for line in text.split("\n"):
        if _TABLE_SEPARATOR_RE.match(line):
            continue
        if _TABLE_ROW_RE.match(line):
            cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
            out_lines.append(" ".join(cell for cell in cells if cell))
        else:
            out_lines.append(line)
    return "\n".join(out_lines)
