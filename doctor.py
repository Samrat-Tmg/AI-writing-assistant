"""First-run check: is everything the assistant needs in place?

Run:  python doctor.py            full check
      python doctor.py --offline  skip the Ollama checks (e.g. before installing it)

Prints plain ASCII so it works in any terminal, and exits 1 if something must be fixed.
"""
import importlib.util
import os
import sys
from collections import namedtuple
from pathlib import Path

import config
from prompts import available_presets
from stories import SUPPORTED_SUFFIXES, list_story_files

MIN_PYTHON = (3, 9)
REQUIRED_PACKAGES = (("rich", "rich"), ("ollama", "ollama"), ("docx", "python-docx"))

Check = namedtuple("Check", "name status detail")  # status: ok | warn | fail | skip


def _writable_target(path):
    """Nearest existing ancestor of path (path itself if it exists)."""
    path = Path(path)
    while not path.exists() and path != path.parent:
        path = path.parent
    return path


def check_python(version=None):
    version = sys.version_info[:3] if version is None else tuple(version)
    label = ".".join(str(part) for part in version[:3])
    if version[:2] >= MIN_PYTHON:
        return Check("Python version", "ok", label)
    need = ".".join(str(part) for part in MIN_PYTHON)
    return Check("Python version", "fail", f"{label} is too old; need {need}+")


def check_packages(find_spec=importlib.util.find_spec):
    results = []
    for module, pip_name in REQUIRED_PACKAGES:
        if find_spec(module) is None:
            results.append(Check(f"Package {pip_name}", "fail", "missing; run: pip install -r requirements.txt"))
        else:
            results.append(Check(f"Package {pip_name}", "ok", "installed"))
    return results


def check_ollama(models_fn=None, model=None):
    """Two checks: Ollama reachable, and the configured model pulled."""
    models_fn = config.ollama_models if models_fn is None else models_fn
    model = config.MODEL if model is None else model
    try:
        available = models_fn()
    except RuntimeError as exc:
        return [
            Check("Ollama running", "fail", f"{exc} Start the Ollama app or run: ollama serve"),
            Check(f"Model '{model}'", "skip", "needs Ollama"),
        ]
    results = [Check("Ollama running", "ok", f"{len(available)} model(s) available")]
    if config.model_is_pulled(model, available):
        results.append(Check(f"Model '{model}'", "ok", "pulled"))
    else:
        results.append(Check(f"Model '{model}'", "fail", f"not pulled; run: ollama pull {model}"))
    return results


def check_folders(data_dir=None, stories_dir=None, style_profile=None, preset=None, prompts_dir=None):
    data_dir = config.DATA_DIR if data_dir is None else Path(data_dir)
    stories_dir = config.STORIES_DIR if stories_dir is None else Path(stories_dir)
    style_profile = config.STYLE_PROFILE if style_profile is None else Path(style_profile)
    preset = config.PRESET if preset is None else preset
    results = []

    target = _writable_target(data_dir)
    if not os.access(str(target), os.W_OK):
        results.append(Check("Data folder", "fail", f"{data_dir} is not writable"))
    elif data_dir.is_dir():
        results.append(Check("Data folder", "ok", str(data_dir)))
    else:
        results.append(Check("Data folder", "ok", f"{data_dir} (will be created on first use)"))

    formats = ", ".join(SUPPORTED_SUFFIXES)
    files = list_story_files(stories_dir)
    if files:
        results.append(Check("Stories", "ok", f"{len(files)} file(s) in {stories_dir}"))
    else:
        results.append(Check("Stories", "warn", f"none found in {stories_dir}; add {formats} files to learn your style"))

    if Path(style_profile).exists():
        results.append(Check("Style profile", "ok", str(style_profile)))
    else:
        results.append(Check("Style profile", "warn", "not created yet; run: python story_memory.py"))

    presets = available_presets(prompts_dir)
    if preset in presets:
        results.append(Check("Prompt preset", "ok", preset))
    else:
        results.append(Check("Prompt preset", "fail", f"'{preset}' unknown; choose one of: {', '.join(sorted(presets))}"))
    return results


def run_checks(offline=False, models_fn=None):
    results = [check_python()]
    results.extend(check_packages())
    if offline:
        results.append(Check("Ollama", "skip", "skipped (--offline)"))
    else:
        results.extend(check_ollama(models_fn))
    results.extend(check_folders())
    return results


MARKS = {"ok": "[ OK ]", "warn": "[WARN]", "fail": "[FAIL]", "skip": "[ -- ]"}


def format_results(results):
    lines = [f"{MARKS[c.status]} {c.name}: {c.detail}" for c in results]
    failures = sum(1 for c in results if c.status == "fail")
    warnings = sum(1 for c in results if c.status == "warn")
    if failures:
        lines.append(f"\n{failures} problem(s) to fix, {warnings} warning(s).")
    elif warnings:
        lines.append(f"\nReady to go, with {warnings} warning(s).")
    else:
        lines.append("\nAll good.")
    return "\n".join(lines)


def main(argv=None):
    config.ensure_utf8_console()
    argv = sys.argv[1:] if argv is None else argv
    results = run_checks(offline="--offline" in argv)
    print(format_results(results))
    return 1 if any(c.status == "fail" for c in results) else 0


if __name__ == "__main__":
    sys.exit(main())
