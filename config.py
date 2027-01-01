"""Central settings: where data lives, which local model and prompt preset to use.

Override with environment variables:
  WRITING_ASSISTANT_HOME     data folder. Default: ./data next to this file if it
                             already exists (older installs), otherwise
                             ~/Documents/AI-Writing-Assistant (or
                             ~/AI-Writing-Assistant if there is no Documents).
  WRITING_ASSISTANT_STORIES  folder with your finished stories
                             (default: <data>/stories)
  WRITING_ASSISTANT_MODEL    Ollama model name (default: mistral)
  WRITING_ASSISTANT_PRESET   prompt preset (default: general; see prompts.py)
"""
import os
import sys
from pathlib import Path

REPO_DIR = Path(__file__).resolve().parent
APP_FOLDER_NAME = "AI-Writing-Assistant"


def resolve_data_dir(env=None, repo_dir=REPO_DIR, home=None):
    """Pick the data folder. Pure function so it can be tested."""
    env = os.environ if env is None else env
    home = Path.home() if home is None else Path(home)

    configured = env.get("WRITING_ASSISTANT_HOME")
    if configured:
        return Path(configured).expanduser()

    legacy = Path(repo_dir) / "data"
    if legacy.is_dir():
        return legacy

    documents = home / "Documents"
    base = documents if documents.is_dir() else home
    return base / APP_FOLDER_NAME


DATA_DIR = resolve_data_dir()
STORIES_DIR = Path(os.environ.get("WRITING_ASSISTANT_STORIES") or DATA_DIR / "stories").expanduser()
BIBLE_DIR = DATA_DIR / "story-bible"
OUTPUT_DIR = DATA_DIR / "output"
PROMPTS_DIR = DATA_DIR / "prompts"
STYLE_PROFILE = BIBLE_DIR / "style_profile.txt"

MODEL = os.environ.get("WRITING_ASSISTANT_MODEL", "mistral")
PRESET = os.environ.get("WRITING_ASSISTANT_PRESET", "general")


def ensure_utf8_console():
    """Avoid UnicodeEncodeError on Windows consoles that default to a legacy code page."""
    for stream in (sys.stdout, sys.stderr):
        reconfigure = getattr(stream, "reconfigure", None)
        if reconfigure:
            try:
                reconfigure(encoding="utf-8", errors="replace")
            except (ValueError, OSError):
                pass


def ollama_chat(messages):
    """Call the local model; raise RuntimeError with a friendly message on failure."""
    try:
        import ollama
    except ImportError:
        raise RuntimeError("The 'ollama' Python package is missing. Run: pip install -r requirements.txt")
    try:
        return ollama.chat(model=MODEL, messages=messages)["message"]["content"]
    except Exception as exc:
        raise RuntimeError(
            f"Could not reach Ollama or model '{MODEL}' ({exc}).\n"
            f"Make sure Ollama is running (start the Ollama app or run 'ollama serve') "
            f"and that you ran: ollama pull {MODEL}"
        ) from exc


def ollama_models():
    """Names of models pulled into the local Ollama; raise RuntimeError if it is unreachable."""
    try:
        import ollama
    except ImportError:
        raise RuntimeError("The 'ollama' Python package is missing. Run: pip install -r requirements.txt")
    try:
        listing = ollama.list()
    except Exception as exc:
        raise RuntimeError(f"Could not reach Ollama ({exc}).") from exc
    return parse_model_names(listing)


def parse_model_names(listing):
    """Handle both the old (dict with 'name') and new (object with 'model') ollama client shapes."""
    if isinstance(listing, dict):
        items = listing.get("models", [])
    else:
        items = getattr(listing, "models", [])
    names = []
    for item in items:
        if isinstance(item, dict):
            name = item.get("model") or item.get("name")
        else:
            name = getattr(item, "model", None) or getattr(item, "name", None)
        if name:
            names.append(name)
    return names


def model_is_pulled(model, available):
    """'mistral' matches 'mistral:latest'; an explicit tag must match exactly."""
    if ":" in model:
        return model in available
    return any(name == model or name.split(":", 1)[0] == model for name in available)
