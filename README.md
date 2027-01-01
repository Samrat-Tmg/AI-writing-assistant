# AI Writing Assistant 🖊️

A private, free, local AI writing assistant for novelists and storytellers.
It runs entirely on your own computer (Ollama + a local model) — no cloud,
no API keys, no data collection. Works offline once the model is downloaded.

Built with Ollama + Mistral + Python.

## What it does
- Reads your existing stories and learns your writing style
- Takes your plot skeletons, scene ideas and rough notes and expands them in your voice
- Saves everything locally — your stories never leave your machine

## Requirements
- Python 3.9+
- [Ollama](https://ollama.com) installed and running
- About 8GB RAM and 15GB free disk space

## Quick Start (Mac / Linux)
```bash
curl -fsSL https://ollama.com/install.sh | sh   # Mac: or install the app from ollama.com
ollama pull mistral
git clone https://github.com/Samrat-Tmg/AI-writing-assistant
cd AI-writing-assistant
pip3 install -r requirements.txt
```

## Quick Start (Windows)
Windows has not been tested yet; please report problems.
```powershell
winget install Ollama.Ollama
ollama pull mistral
git clone https://github.com/Samrat-Tmg/AI-writing-assistant
cd AI-writing-assistant
pip install -r requirements.txt
```

## Using it
1. Put your finished stories (`.docx`) in `data/stories/` inside the repo
   (created on first run).
2. Learn your style: `python3 story_memory.py`
3. Write: `python3 writer.py`
4. Or use the menu for everything: `python3 launch.py`

(On Windows use `python` instead of `python3`.)

## Configuration
All paths live in `config.py` and can be overridden with environment variables:

| Variable | Default | Meaning |
|---|---|---|
| `WRITING_ASSISTANT_HOME` | `./data` | Where output, style profile, etc. are stored |
| `WRITING_ASSISTANT_STORIES` | `<home>/stories` | Folder with your stories |
| `WRITING_ASSISTANT_MODEL` | `mistral` | Ollama model name |

## Privacy
Your stories and style profile stay on your machine. Add `data/` to your
`.gitignore` so they can never be uploaded by accident.

## License
MIT License — free to use, modify, and distribute.
