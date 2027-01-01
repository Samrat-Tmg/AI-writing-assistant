"""Central settings: where data lives and which local model to use.

Override with environment variables:
  WRITING_ASSISTANT_HOME  data folder (default: ./data next to this file)
  WRITING_ASSISTANT_STORIES  folder with your finished stories
                             (default: <data>/stories)
  WRITING_ASSISTANT_MODEL  Ollama model name (default: mistral)
"""
import os
from pathlib import Path

REPO_DIR = Path(__file__).resolve().parent

DATA_DIR = Path(os.environ.get("WRITING_ASSISTANT_HOME") or REPO_DIR / "data").expanduser()
STORIES_DIR = Path(os.environ.get("WRITING_ASSISTANT_STORIES") or DATA_DIR / "stories").expanduser()
BIBLE_DIR = DATA_DIR / "story-bible"
OUTPUT_DIR = DATA_DIR / "output"
NOVELS_DIR = DATA_DIR / "novels"
SHORT_DIR = DATA_DIR / "short-stories"
SESSIONS_DIR = DATA_DIR / "sessions"
STYLE_PROFILE = BIBLE_DIR / "style_profile.txt"

MODEL = os.environ.get("WRITING_ASSISTANT_MODEL", "mistral")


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
        )
