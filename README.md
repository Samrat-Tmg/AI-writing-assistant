# AI Writing Assistant 🖊️

A private, free, local AI writing assistant for novelists and storytellers.
It runs entirely on your own computer (Ollama + a local model): no cloud, no
API keys, no data collection. It works offline once the model is downloaded.

It is an **assistant, not a ghostwriter**: you stay in charge of the story.

## What it does
- Reads your existing stories (`.docx`, `.txt`, `.md`) and learns your writing style
- Takes your plot skeletons, scene ideas and rough notes and expands them in your voice
- Works with any genre; the first-person-present psychological-horror voice is just one preset
- Checks your own text for overused words and likely passive voice (no AI involved, works offline)
- Saves everything locally. Your stories never leave your machine

## Requirements
- Python 3.9+
- [Ollama](https://ollama.com) installed and running, with a model pulled (default: `mistral`)
- About 8 GB RAM and 15 GB free disk space

## Quick start

### Windows
```powershell
winget install Ollama.Ollama
ollama pull mistral
git clone https://github.com/Samrat-Tmg/AI-writing-assistant
cd AI-writing-assistant
.\run.bat
```

`run.bat` checks Python and Ollama, creates a private virtual environment in
`.venv`, installs the requirements, and opens the menu. You can also
double-click it. If Python is missing, install it from
[python.org](https://www.python.org/downloads/) and tick **Add python.exe to PATH**.

> **Windows status:** the Windows launcher and the code paths have **not been run
> on a real Windows machine by the author**. They are verified only by the
> automated tests and launcher smoke test on GitHub's `windows-latest` runner
> (see `.github/workflows/tests.yml`). Please report anything that breaks.

### macOS / Linux
```bash
curl -fsSL https://ollama.com/install.sh | sh   # macOS: or install the app from ollama.com
ollama pull mistral
git clone https://github.com/Samrat-Tmg/AI-writing-assistant
cd AI-writing-assistant
./run.sh
```

### Manual setup (any OS)
```bash
pip install -r requirements.txt
python launch.py
```
(Use `python3`/`pip3` on macOS and Linux if `python` is not found.)

## Using it
1. Put your finished stories (`.docx`, `.txt` or `.md`) in the **stories folder**
   (see [Where your files live](#where-your-files-live)).
2. **Analyze** to learn your style: menu option 2, or `python story_memory.py`.
   Every story contributes equally to the analysis.
3. **Write**: menu option 1, or `python writer.py`.
4. **Check a story** for repeated words and passive voice: menu option 4, or `python checks.py`.
   The passive-voice list is a heuristic, so expect a few false hits; nothing is changed in your files.
5. Anything wrong? Run the **doctor**: menu option 5, `run.bat doctor`,
   `./run.sh doctor`, or `python doctor.py`. It checks Python, packages,
   whether Ollama is running, whether the model is pulled, and your folders.
   Add `--offline` to skip the Ollama checks.

Generated text is only saved when you say so, and never overwrites an existing file.

## Where your files live
By default the data folder is:

| If... | Data folder |
|---|---|
| `WRITING_ASSISTANT_HOME` is set | that folder |
| a `data/` folder already exists next to the code (older installs) | that `data/` folder |
| otherwise | `Documents/AI-Writing-Assistant` in your home folder (or the home folder itself if there is no `Documents`) |

Inside it: `stories/` (your finished stories), `story-bible/` (the learned style
profile), `output/` (text you chose to save) and optionally `prompts/`.
The default folder is outside the repository, so your writing cannot be
committed by accident. If you point `WRITING_ASSISTANT_HOME` somewhere inside a
clone, keep it out of git (the repo's `.gitignore` already ignores `data/`).

## Configuration
All settings live in `config.py` and can be overridden with environment variables:

| Variable | Default | Meaning |
|---|---|---|
| `WRITING_ASSISTANT_HOME` | see above | Data folder |
| `WRITING_ASSISTANT_STORIES` | `<home>/stories` | Folder with your stories |
| `WRITING_ASSISTANT_MODEL` | `mistral` | Ollama model name |
| `WRITING_ASSISTANT_PRESET` | `general` | Prompt preset (`general`, `horror`, or your own) |

Set a variable for one session, e.g. `set WRITING_ASSISTANT_PRESET=horror`
(Windows cmd), `$env:WRITING_ASSISTANT_PRESET="horror"` (PowerShell) or
`export WRITING_ASSISTANT_PRESET=horror` (macOS/Linux), then start the app.

### Prompt presets
- `general`: genre-neutral; follows whatever voice your style profile describes.
- `horror`: the original first-person-present, psychological-horror voice.
- Your own: create `<data folder>/prompts/<name>.txt` containing one rule per
  line (for example `- Keep sentences short`), then set
  `WRITING_ASSISTANT_PRESET=<name>`. A file named `general.txt` or `horror.txt`
  replaces the built-in preset.

## Development
```bash
pip install -r requirements-dev.txt
python -m pytest
```
The tests cover everything that does not need a language model; Ollama is
mocked, so it does not have to be installed. CI runs them on Windows, macOS and
Linux.

## Privacy
Your stories and style profile stay on your machine. The only network traffic
is between the app and your local Ollama server. Nothing is uploaded or
tracked.

## License
MIT License: free to use, modify, and distribute.
