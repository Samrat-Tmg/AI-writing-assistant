# DEVLOG

## 2027-01-01
- Added `config.py` (single place for data folder, stories folder, model name; env overrides) and `requirements.txt`.
- `launch.py`: fixed paths, pointed "Write" at `writer.py`, removed the dead Research entry, explicit UTF-8.
- `writer.py` / `story_memory.py`: use config, friendly errors for missing style profile, missing stories folder, Ollama not running.
- README rewritten with consistent install steps per OS (Windows untested).
- Noticed: the system prompt is still hardcoded to first-person-present psychological horror; style analysis only samples the first 3000 words.
- Next: (b) Windows launcher and remaining POSIX assumptions, then (c)/(d).

## 2027-01-01 (later): "Now" phase
- Direction: assistant, not ghostwriter; local-first.
- Review fixes from PR #1:
  - `writer.py` no longer guesses errors from `output.startswith("❌")`; `generate()` raises `RuntimeError` and `main()` catches it. (A test covers model output that itself starts with ❌.)
  - `launch.py`: all imports at the top, `pathlib` throughout, no more `os.path`/`os.walk` mix.
  - `read_docx` errors are now `StoryReadError`; unreadable files are skipped with a warning.
  - Removed the novels/short-stories/sessions folders and tables nothing ever created. Stats now show the stories folder and saved output.
  - Clean storage only offers folders the tool creates (output, style profile) and requires typing the folder name; it refuses paths outside the data folder and never touches the stories folder.
  - README no longer tells people to add `data/` to `.gitignore` (already ignored).
  - `requirements.txt` has minimum versions; `requirements-dev.txt` adds pytest.
- Default data folder moved out of the repo to `Documents/AI-Writing-Assistant` (an existing `./data` is still used; `WRITING_ASSISTANT_HOME` overrides).
- New: `run.bat` (Windows) and `run.sh` (macOS/Linux) launchers; `doctor.py` (also in the menu); prompt presets in `prompts.py` (`general` default, `horror` = the old voice, custom files in `<data>/prompts/`); style analysis samples every story evenly and reads `.docx`/`.txt`/`.md`.
- Behaviour change: the default preset is now `general`. Set `WRITING_ASSISTANT_PRESET=horror` for the previous voice.
- `writer.py` now continues without a style profile (with a notice) instead of refusing to start, and never overwrites an existing output file.
- Tests: 54 pytest tests for the non-LLM logic, Ollama mocked. CI workflow runs them on ubuntu/windows/macos plus a launcher smoke test.
- Verified locally (macOS, Python 3.12): `py_compile`, `pytest`, `./run.sh doctor --offline` from a clean clone state, and a scripted pass through the menu/stats/clean flow against a temp data folder. **Not run by hand: Windows (`run.bat`), Python 3.9, or a real Ollama model.** The Windows check is the CI job on `windows-latest`; its first run is still to be seen.
- Not done yet: story bible, revision reports, continuity checks, diff-based revision.

## 2027-01-02
- Removed `ROADMAP.md` from the repo; the plan is my own working note, not a project file.
- Added `checks.py` (menu option 4): repeated-word and passive-voice report for one story. Pure heuristics, no LLM, read-only. 8 new tests (62 total, passing locally on macOS, Python 3.12).
- Menu renumbered: Doctor is now 5, Clean storage 6, Exit 7.
- Still open: story bible, continuity checks, diff-based paragraph revision, chapter summaries; Windows and Python 3.9 still unverified locally.
