import doctor


def statuses(checks):
    return {c.name: c.status for c in checks}


def test_python_version_check():
    assert doctor.check_python((3, 12, 1)).status == "ok"
    assert doctor.check_python((3, 8, 10)).status == "fail"
    assert doctor.check_python((3, 9, 0)).status == "ok"


def test_missing_packages_are_reported():
    result = doctor.check_packages(find_spec=lambda name: None if name == "docx" else object())
    assert statuses(result) == {
        "Package rich": "ok", "Package ollama": "ok", "Package python-docx": "fail"}


def test_ollama_unreachable_fails_and_skips_model():
    def down():
        raise RuntimeError("Could not reach Ollama (refused).")

    result = doctor.check_ollama(models_fn=down, model="mistral")
    assert [c.status for c in result] == ["fail", "skip"]
    assert "ollama serve" in result[0].detail


def test_model_pulled_and_not_pulled():
    ok = doctor.check_ollama(models_fn=lambda: ["mistral:latest"], model="mistral")
    assert [c.status for c in ok] == ["ok", "ok"]
    missing = doctor.check_ollama(models_fn=lambda: ["llama3:8b"], model="mistral")
    assert [c.status for c in missing] == ["ok", "fail"]
    assert "ollama pull mistral" in missing[1].detail


def test_folder_checks_with_fresh_install(tmp_path):
    result = doctor.check_folders(
        data_dir=tmp_path / "new", stories_dir=tmp_path / "new" / "stories",
        style_profile=tmp_path / "new" / "style.txt", preset="general", prompts_dir=tmp_path / "p")
    assert statuses(result) == {
        "Data folder": "ok", "Stories": "warn", "Style profile": "warn", "Prompt preset": "ok"}


def test_folder_checks_when_ready(tmp_path):
    (tmp_path / "stories").mkdir()
    (tmp_path / "stories" / "a.txt").write_text("hi")
    (tmp_path / "style.txt").write_text("profile")
    result = doctor.check_folders(
        data_dir=tmp_path, stories_dir=tmp_path / "stories",
        style_profile=tmp_path / "style.txt", preset="horror", prompts_dir=tmp_path / "p")
    assert set(statuses(result).values()) == {"ok"}


def test_unknown_preset_fails(tmp_path):
    result = doctor.check_folders(
        data_dir=tmp_path, stories_dir=tmp_path, style_profile=tmp_path / "s", preset="zzz",
        prompts_dir=tmp_path / "p")
    assert statuses(result)["Prompt preset"] == "fail"


def test_main_exit_codes(monkeypatch, capsys):
    monkeypatch.setattr(doctor, "run_checks", lambda offline=False: [doctor.Check("x", "ok", "fine")])
    assert doctor.main([]) == 0
    monkeypatch.setattr(doctor, "run_checks", lambda offline=False: [doctor.Check("x", "fail", "broken")])
    assert doctor.main([]) == 1
    assert "problem(s) to fix" in capsys.readouterr().out


def test_offline_skips_ollama():
    def must_not_be_called():
        raise AssertionError("Ollama should not be contacted with --offline")

    result = doctor.run_checks(offline=True, models_fn=must_not_be_called)
    assert statuses(result)["Ollama"] == "skip"
