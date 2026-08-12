"""Builds small PDF fixtures on the fly with PyMuPDF, instead of committing
binary .pdf files to the repo.
"""

import pymupdf
import pytest


@pytest.fixture
def simple_pdf(tmp_path):
    doc = pymupdf.open()
    page = doc.new_page()
    page.insert_text((72, 72), "Hello World", fontsize=20)
    page.insert_text((72, 100), "This is a simple test paragraph.", fontsize=11)
    path = tmp_path / "simple.pdf"
    doc.save(path)
    doc.close()
    return path


@pytest.fixture
def table_pdf(tmp_path):
    """A table with drawn grid lines - pymupdf4llm's default "lines_strict"
    table detection needs actual ruling lines, not just aligned text.
    """
    doc = pymupdf.open()
    page = doc.new_page()
    page.insert_text((72, 72), "Table Test", fontsize=20)

    rows = [["Name", "Age", "City"], ["Alice", "30", "NYC"], ["Bob", "25", "LA"]]
    col_width, row_height = 100, 20
    origin_x, origin_y = 72, 110
    n_cols, n_rows = 3, len(rows)

    for r in range(n_rows + 1):
        y = origin_y + r * row_height
        page.draw_line((origin_x, y), (origin_x + n_cols * col_width, y))
    for c in range(n_cols + 1):
        x = origin_x + c * col_width
        page.draw_line((x, origin_y), (x, origin_y + n_rows * row_height))

    for r, row in enumerate(rows):
        for c, cell in enumerate(row):
            x = origin_x + c * col_width + 5
            y = origin_y + r * row_height + 14
            page.insert_text((x, y), cell, fontsize=10)

    path = tmp_path / "table.pdf"
    doc.save(path)
    doc.close()
    return path


@pytest.fixture
def image_pdf(tmp_path):
    doc = pymupdf.open()
    page = doc.new_page()
    page.insert_text((72, 72), "Image Test", fontsize=20)
    pix = pymupdf.Pixmap(pymupdf.csRGB, pymupdf.IRect(0, 0, 50, 50))
    pix.set_rect(pix.irect, (255, 0, 0))
    page.insert_image(pymupdf.Rect(72, 100, 172, 200), pixmap=pix)
    path = tmp_path / "image.pdf"
    doc.save(path)
    doc.close()
    return path
