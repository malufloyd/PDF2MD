import re

import pytest

from app import converter

_IMAGE_LINK_RE = re.compile(r"!\[[^\]]*\]\(([^)]+)\)")


def _image_link(text: str) -> str:
    match = _IMAGE_LINK_RE.search(text)
    assert match, f"no image link found in: {text!r}"
    return match.group(1)


def test_convert_ai_none_keeps_tables_drops_images(image_pdf, table_pdf, tmp_path):
    out_dir = tmp_path / "out"
    out_dir.mkdir()

    text = converter.convert_ai(image_pdf, "none", out_dir)
    assert "![" not in text
    assert not (out_dir / "assets").exists()

    text = converter.convert_ai(table_pdf, "none", out_dir)
    assert "|" in text
    assert "Alice" in text and "NYC" in text


def test_convert_ai_refs_extracts_images_with_relative_link(image_pdf, tmp_path):
    out_dir = tmp_path / "out"
    out_dir.mkdir()

    text = converter.convert_ai(image_pdf, "refs", out_dir)

    assets_dir = out_dir / "assets" / image_pdf.stem
    assert assets_dir.exists()
    (image_file,) = assets_dir.glob("*.png")

    link = _image_link(text)
    assert not link.startswith("/")  # must be relative, not absolute
    assert (out_dir / link).resolve() == image_file.resolve()


def test_convert_ai_plain_has_no_tables_or_images(image_pdf, table_pdf, tmp_path):
    out_dir = tmp_path / "out"
    out_dir.mkdir()

    text = converter.convert_ai(table_pdf, "plain", out_dir)
    assert "|" not in text
    assert "Alice" in text and "NYC" in text

    text = converter.convert_ai(image_pdf, "plain", out_dir)
    assert "![" not in text


def test_convert_ai_invalid_image_mode_raises(simple_pdf, tmp_path):
    with pytest.raises(ValueError):
        converter.convert_ai(simple_pdf, "bogus", tmp_path)


def test_convert_human_embed_extracts_images_with_relative_link(image_pdf, tmp_path):
    out_dir = tmp_path / "out"
    out_dir.mkdir()

    text = converter.convert_human(image_pdf, "embed", out_dir)

    assets_dir = out_dir / "assets" / image_pdf.stem
    assert assets_dir.exists()
    (image_file,) = assets_dir.glob("*.png")

    link = _image_link(text)
    assert not link.startswith("/")
    assert (out_dir / link).resolve() == image_file.resolve()


def test_convert_human_none_drops_images_keeps_tables(image_pdf, table_pdf, tmp_path):
    out_dir = tmp_path / "out"
    out_dir.mkdir()

    text = converter.convert_human(image_pdf, "none", out_dir)
    assert "![" not in text
    assert not (out_dir / "assets").exists()

    text = converter.convert_human(table_pdf, "none", out_dir)
    assert "|" in text
    assert "Alice" in text and "NYC" in text


def test_convert_human_invalid_image_mode_raises(simple_pdf, tmp_path):
    with pytest.raises(ValueError):
        converter.convert_human(simple_pdf, "bogus", tmp_path)


def test_convert_ai_tidies_whitespace(simple_pdf, tmp_path):
    text = converter.convert_ai(simple_pdf, "none", tmp_path)
    assert "\n\n\n" not in text
    assert text == text.rstrip("\n") + "\n"
