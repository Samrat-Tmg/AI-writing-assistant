# Roadmap

## Direction

This is an **assistant, not a ghostwriter**. The author stays in control of the
story; the tool helps with the parts small local models are actually good at
(checking, summarising, remembering, suggesting) rather than writing whole
chapters for you.

Ground rules for every item below:

- **Local-first.** No cloud, no API keys, works offline once the model is pulled.
- **No heavy dependencies.** Python + Ollama + a few small libraries.
- **Never overwrite the author's text.** Anything that rewrites shows a diff or
  writes a new file.
- **Honest about verification.** Windows support is checked by CI on
  `windows-latest`, not by hand, until someone confirms it on a real machine.

Status legend: ✅ done · 🚧 partly done · ⬜ not started.

## Now — a solid, portable foundation

| | Item |
|---|---|
| ✅ | Windows launcher (`run.bat`) plus `run.sh` for macOS/Linux: check Python and Ollama, create a venv, install requirements, start the app. `run.sh` was run locally on macOS; `run.bat` has not been run by hand |
| ✅ | CI running the tests on Windows, macOS and Linux, plus a launcher smoke test on each (workflow written; its first run on GitHub is the real Windows verification) |
| ✅ | `doctor` command: Python version, packages, Ollama reachable, model pulled, folders writable, stories found, style profile present |
| ✅ | Genre-neutral, configurable prompts; the first-person-present psychological-horror voice is one preset; custom presets are plain text files |
| ✅ | Style analysis samples *all* stories evenly (not just the first 3000 words of the alphabetically first ones) and reads `.docx`, `.txt` and `.md` |
| ✅ | Errors are exceptions, not emoji-prefixed strings; unreadable story files are skipped with a warning instead of crashing |
| ✅ | Safer data handling: user-level default data folder, type-the-folder-name confirmation before deleting, stats that reflect folders the tool really creates |
| ✅ | pytest suite for all non-LLM logic (Ollama is mocked) |
| ⬜ | Confirm the Windows path on a real machine and fix whatever CI can't catch (console fonts, antivirus prompts, Ollama on PATH) |

## Next — be useful while revising, not just drafting

1. **Story bible** (local, plain files): characters, locations, timeline and
   open plot threads. Start as hand-editable Markdown/JSON, with an optional
   "suggest entries from this chapter" step the author approves line by line.
2. **Non-LLM revision reports** (fast, deterministic, work without Ollama):
   repeated words and phrases, passive-voice candidates, sentence-length
   rhythm, filler-word counts.
3. **Continuity checks:** compare a chapter against the story bible and list
   possible contradictions as *questions* for the author ("Chapter 3 says Mara
   is left-handed; chapter 1 says right-handed — intended?"). Report only;
   never edit.
4. **Paragraph revision shown as a diff.** The model proposes a rewrite, the
   tool shows a word-level diff, and the author accepts or rejects each change.
   Original text is never overwritten; accepted revisions go to a new file.
5. **Chapter summaries** stored in the story bible, so later prompts can use a
   short summary instead of the whole manuscript (matters for small context
   windows).
6. **Per-project settings** (preset, model, stories folder) in a small config
   file, so several books can live side by side.

## Later — polish and reach

- Installable package (`pipx install`) with a `writing-assistant` command, so
  the launcher scripts become optional.
- Model recommendations by available RAM, and a check that the chosen model
  fits.
- Style profile versions: keep history and let the author edit the profile by
  hand before it is used.
- Export: stitch accepted chapters into a single `.docx`/`.md` manuscript.
- A simple local web UI, only if the terminal UI proves limiting.
- Type hints and a linter in CI once the module layout settles.

## Non-goals

- Cloud sync, accounts, telemetry, or any network call besides the local
  Ollama server.
- One-click "write my novel" generation.
- Bundling a model or Ollama itself.
