import sys
import types

import pytest

import config


def test_env_var_wins(tmp_path):
    env = {"WRITING_ASSISTANT_HOME": str(tmp_path / "mine")}
    assert config.resolve_data_dir(env, repo_dir=tmp_path, home=tmp_path) == tmp_path / "mine"


def test_legacy_data_folder_is_kept(tmp_path):
    (tmp_path / "repo" / "data").mkdir(parents=True)
    result = config.resolve_data_dir({}, repo_dir=tmp_path / "repo", home=tmp_path / "home")
    assert result == tmp_path / "repo" / "data"


def test_default_is_documents_when_present(tmp_path):
    (tmp_path / "Documents").mkdir()
    result = config.resolve_data_dir({}, repo_dir=tmp_path / "repo", home=tmp_path)
    assert result == tmp_path / "Documents" / config.APP_FOLDER_NAME


def test_default_falls_back_to_home(tmp_path):
    result = config.resolve_data_dir({}, repo_dir=tmp_path / "repo", home=tmp_path)
    assert result == tmp_path / config.APP_FOLDER_NAME


def test_parse_model_names_new_and_old_clients():
    new = types.SimpleNamespace(models=[types.SimpleNamespace(model="mistral:latest")])
    old = {"models": [{"name": "llama3:8b"}]}
    assert config.parse_model_names(new) == ["mistral:latest"]
    assert config.parse_model_names(old) == ["llama3:8b"]
    assert config.parse_model_names({"models": []}) == []


@pytest.mark.parametrize("model, available, expected", [
    ("mistral", ["mistral:latest"], True),
    ("mistral", ["mistral-nemo:latest"], False),
    ("mistral:7b", ["mistral:latest"], False),
    ("mistral:7b", ["mistral:7b"], True),
    ("mistral", [], False),
])
def test_model_is_pulled(model, available, expected):
    assert config.model_is_pulled(model, available) is expected


def _fake_ollama(monkeypatch, **attrs):
    module = types.ModuleType("ollama")
    for name, value in attrs.items():
        setattr(module, name, value)
    monkeypatch.setitem(sys.modules, "ollama", module)


def test_ollama_chat_returns_content(monkeypatch):
    _fake_ollama(monkeypatch, chat=lambda model, messages: {"message": {"content": "hello"}})
    assert config.ollama_chat([{"role": "user", "content": "hi"}]) == "hello"


def test_ollama_chat_wraps_failures(monkeypatch):
    def boom(model, messages):
        raise ConnectionError("refused")

    _fake_ollama(monkeypatch, chat=boom)
    with pytest.raises(RuntimeError, match="ollama pull"):
        config.ollama_chat([])


def test_ollama_models_unreachable(monkeypatch):
    def boom():
        raise ConnectionError("refused")

    _fake_ollama(monkeypatch, list=boom)
    with pytest.raises(RuntimeError, match="Could not reach Ollama"):
        config.ollama_models()


def test_ollama_models_lists_names(monkeypatch):
    _fake_ollama(monkeypatch, list=lambda: {"models": [{"model": "mistral:latest"}]})
    assert config.ollama_models() == ["mistral:latest"]


def test_ensure_utf8_console_survives_streams_without_reconfigure(monkeypatch):
    monkeypatch.setattr(sys, "stdout", types.SimpleNamespace())
    config.ensure_utf8_console()
