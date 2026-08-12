from app import config


def test_load_prefs_returns_defaults_when_no_file(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "user_data_dir", lambda name: str(tmp_path))
    assert config.load_prefs() == config.DEFAULTS


def test_save_then_load_roundtrip(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "user_data_dir", lambda name: str(tmp_path))
    config.save_prefs({"output_types": ["ai"], "ai_image_mode": "plain"})

    loaded = config.load_prefs()
    assert loaded["output_types"] == ["ai"]
    assert loaded["ai_image_mode"] == "plain"
    assert loaded["human_image_mode"] == config.DEFAULTS["human_image_mode"]


def test_save_ignores_unknown_keys(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "user_data_dir", lambda name: str(tmp_path))
    config.save_prefs({"totally_unknown": "value"})
    assert "totally_unknown" not in config.load_prefs()


def test_load_prefs_tolerates_corrupt_file(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "user_data_dir", lambda name: str(tmp_path))
    path = tmp_path / "prefs.json"
    path.write_text("{not valid json")
    assert config.load_prefs() == config.DEFAULTS
