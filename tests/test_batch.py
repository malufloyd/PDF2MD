from pathlib import Path

from app import batch


def test_find_pdfs_single_file(simple_pdf):
    assert batch.find_pdfs(simple_pdf) == [simple_pdf]


def test_find_pdfs_non_pdf_file_returns_empty(tmp_path):
    txt = tmp_path / "notes.txt"
    txt.write_text("hi")
    assert batch.find_pdfs(txt) == []


def test_find_pdfs_recurses_into_subfolders(tmp_path):
    (tmp_path / "a.pdf").write_bytes(b"%PDF-1.4")
    sub = tmp_path / "sub"
    sub.mkdir()
    (sub / "b.pdf").write_bytes(b"%PDF-1.4")
    (sub / "ignore.txt").write_text("nope")

    found = batch.find_pdfs(tmp_path)
    assert found == sorted([tmp_path / "a.pdf", sub / "b.pdf"])


def test_output_path_for_single_file():
    pdf = Path("/docs/report.pdf")
    out = batch.output_path_for(
        pdf, source_root=pdf.parent, output_root=Path("/docs/MD"), suffix=".ai.md"
    )
    assert out == Path("/docs/MD/report.ai.md")


def test_output_path_for_mirrors_subfolders():
    source_root = Path("/docs")
    pdf = Path("/docs/2024/q1/report.pdf")
    out = batch.output_path_for(pdf, source_root=source_root, output_root=Path("/docs/MD"), suffix=".human.md")
    assert out == Path("/docs/MD/2024/q1/report.human.md")
