# DEVLOG

## 2027-01-01
- Added `config.py` (single place for data folder, stories folder, model name; env overrides) and `requirements.txt`.
- `launch.py`: fixed paths, pointed "Write" at `writer.py`, removed the dead Research entry, explicit UTF-8.
- `writer.py` / `story_memory.py`: use config, friendly errors for missing style profile, missing stories folder, Ollama not running.
- README rewritten with consistent install steps per OS (Windows untested).
- Noticed: the system prompt is still hardcoded to first-person-present psychological horror; style analysis only samples the first 3000 words.
- Next: (b) Windows launcher and remaining POSIX assumptions, then (c)/(d).
