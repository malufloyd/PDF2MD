from app.api import Api


def test_run_conversion_single_file_ai_only(simple_pdf, tmp_path):
    api = Api()
    out_root = tmp_path / "MD"

    api._run_conversion(
        str(simple_pdf),
        str(out_root),
        {"output_types": ["ai"], "ai_image_mode": "none", "human_image_mode": "embed"},
    )

    assert (out_root / "simple.ai.md").exists()
    assert not (out_root / "simple.human.md").exists()
    assert "Hello World" in (out_root / "simple.ai.md").read_text()


def test_run_conversion_both_output_types(simple_pdf, tmp_path):
    api = Api()
    out_root = tmp_path / "MD"

    api._run_conversion(
        str(simple_pdf),
        str(out_root),
        {"output_types": ["ai", "human"], "ai_image_mode": "none", "human_image_mode": "embed"},
    )

    assert (out_root / "simple.ai.md").exists()
    assert (out_root / "simple.human.md").exists()


def test_run_conversion_folder_mirrors_subfolders(tmp_path, simple_pdf, table_pdf):
    source = tmp_path / "source"
    sub = source / "sub"
    sub.mkdir(parents=True)
    (source / "top.pdf").write_bytes(simple_pdf.read_bytes())
    (sub / "nested.pdf").write_bytes(table_pdf.read_bytes())

    api = Api()
    out_root = tmp_path / "MD"
    api._run_conversion(
        str(source),
        str(out_root),
        {"output_types": ["ai"], "ai_image_mode": "none", "human_image_mode": "embed"},
    )

    assert (out_root / "top.ai.md").exists()
    assert (out_root / "sub" / "nested.ai.md").exists()


def test_run_conversion_records_error_without_raising(tmp_path):
    bad_pdf = tmp_path / "broken.pdf"
    bad_pdf.write_bytes(b"not a real pdf")

    api = Api()
    events = []
    api._emit = lambda name, *args: events.append((name, args))  # type: ignore[method-assign]

    api._run_conversion(
        str(bad_pdf),
        str(tmp_path / "MD"),
        {"output_types": ["ai"], "ai_image_mode": "none", "human_image_mode": "embed"},
    )

    progress_events = [e for e in events if e[0] == "onProgress"]
    assert progress_events[0][1][1] == "error"
    complete_events = [e for e in events if e[0] == "onComplete"]
    assert complete_events[0][1] == (0, 1, str(tmp_path / "MD"))
