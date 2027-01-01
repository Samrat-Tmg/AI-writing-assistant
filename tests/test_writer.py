import builtins

import pytest

import writer


def feed(monkeypatch, answers):
    answers = iter(answers)
    monkeypatch.setattr(builtins, "input", lambda *a: next(answers))


def test_generate_propagates_runtime_error(monkeypatch):
    def boom(messages):
        raise RuntimeError("Ollama is down")

    monkeypatch.setattr(writer, "ollama_chat", boom)
    with pytest.raises(RuntimeError, match="Ollama is down"):
        writer.generate("system", "user")


def test_generate_sends_system_and_user_messages(monkeypatch):
    seen = {}

    def fake(messages):
        seen["messages"] = messages
        return "text"

    monkeypatch.setattr(writer, "ollama_chat", fake)
    assert writer.generate("SYS", "USR") == "text"
    assert seen["messages"] == [{"role": "system", "content": "SYS"}, {"role": "user", "content": "USR"}]


def test_build_user_prompt_variants():
    assert "Genre: noir" in writer.build_user_prompt("1", "plot", "noir")
    assert "Genre" not in writer.build_user_prompt("1", "plot", "")
    assert "Direction:\nwest" in writer.build_user_prompt("6", "last", "west")
    for choice in "12345":
        assert "idea" in writer.build_user_prompt(choice, "idea")
    with pytest.raises(ValueError):
        writer.build_user_prompt("9", "idea")


def test_save_output_never_overwrites(tmp_path):
    first = writer.save_output("one", "chapter", folder=tmp_path)
    second = writer.save_output("two", "chapter", folder=tmp_path)
    assert first.name == "chapter.txt" and second.name == "chapter-2.txt"
    assert first.read_text(encoding="utf-8") == "one"


def test_save_output_strips_directories_from_filename(tmp_path):
    path = writer.save_output("x", "../../escape.txt", folder=tmp_path)
    assert path.parent == tmp_path


def test_error_is_reported_without_offering_to_save(monkeypatch, capsys, tmp_path):
    monkeypatch.setattr(writer, "STYLE_PROFILE", tmp_path / "missing.txt")

    def boom(messages):
        raise RuntimeError("down")

    monkeypatch.setattr(writer, "ollama_chat", boom)
    # choice 2, idea + blank-line terminator, then exit; a save prompt would exhaust the input
    feed(monkeypatch, ["2", "a scene", "", "", "7"])
    writer.main()
    out = capsys.readouterr().out
    assert "down" in out
    assert "Save this output" not in out


def test_output_starting_with_an_emoji_is_still_treated_as_output(monkeypatch, tmp_path):
    """The old code guessed errors from the text; model output is now never inspected."""
    monkeypatch.setattr(writer, "STYLE_PROFILE", tmp_path / "missing.txt")
    monkeypatch.setattr(writer, "OUTPUT_DIR", tmp_path / "out")
    monkeypatch.setattr(writer, "ollama_chat", lambda messages: "❌ the villain's mark")
    feed(monkeypatch, ["3", "rough", "", "", "y", "kept.txt", "7"])
    writer.main()
    assert (tmp_path / "out" / "kept.txt").read_text(encoding="utf-8") == "❌ the villain's mark"


def test_unknown_preset_is_reported(monkeypatch, capsys, tmp_path):
    monkeypatch.setattr(writer, "PRESET", "nope")
    monkeypatch.setattr(writer, "STYLE_PROFILE", tmp_path / "missing.txt")
    writer.main()
    assert "Unknown preset" in capsys.readouterr().out
