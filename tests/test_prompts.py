import pytest

import prompts


def test_general_preset_is_genre_neutral(tmp_path):
    text = prompts.build_system_prompt("STYLE TEXT", "general", prompts_dir=tmp_path)
    assert "STYLE TEXT" in text
    assert "horror" not in text.lower()
    assert "first person" not in text.lower()


def test_horror_preset_keeps_original_voice(tmp_path):
    text = prompts.build_system_prompt("STYLE TEXT", "horror", prompts_dir=tmp_path)
    assert "first person present tense" in text
    assert "psychological horror" in text


def test_style_section_is_optional(tmp_path):
    text = prompts.build_system_prompt(None, "general", prompts_dir=tmp_path)
    assert "STYLE PROFILE" not in text


def test_custom_preset_from_file(tmp_path):
    (tmp_path / "noir.txt").write_text("- Short sentences\n- Rain, always rain\n", encoding="utf-8")
    assert "noir" in prompts.available_presets(tmp_path)
    assert "Rain, always rain" in prompts.build_system_prompt(None, "noir", prompts_dir=tmp_path)


def test_custom_file_overrides_builtin_and_blank_files_are_ignored(tmp_path):
    (tmp_path / "general.txt").write_text("- My own rule", encoding="utf-8")
    (tmp_path / "empty.txt").write_text("  \n", encoding="utf-8")
    presets = prompts.available_presets(tmp_path)
    assert presets["general"] == "- My own rule"
    assert "empty" not in presets


def test_unknown_preset_lists_choices(tmp_path):
    with pytest.raises(ValueError, match="general"):
        prompts.build_system_prompt(None, "nope", prompts_dir=tmp_path)
