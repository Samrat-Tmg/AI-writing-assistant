#!/usr/bin/env sh
# Start the AI Writing Assistant on macOS / Linux.
#   ./run.sh                   open the menu
#   ./run.sh doctor [--offline]  check the setup
# Creates a private virtual environment (.venv) on first run and installs requirements.
cd "$(dirname "$0")" || exit 1

PY=""
for candidate in python3 python; do
    if command -v "$candidate" >/dev/null 2>&1 &&
       "$candidate" -c 'import sys; sys.exit(0 if sys.version_info >= (3, 9) else 1)' >/dev/null 2>&1; then
        PY="$candidate"
        break
    fi
done
if [ -z "$PY" ]; then
    echo "Python 3.9 or newer was not found. Install it from https://www.python.org/downloads/ and try again."
    exit 1
fi

if ! command -v ollama >/dev/null 2>&1; then
    echo "Note: Ollama was not found. Install it from https://ollama.com, then run: ollama pull mistral"
fi

if [ ! -x .venv/bin/python ]; then
    echo "Creating virtual environment in .venv ..."
    "$PY" -m venv .venv || { echo "Could not create a virtual environment."; exit 1; }
fi

if ! .venv/bin/python -m pip install -q --disable-pip-version-check -r requirements.txt; then
    echo "Warning: could not install requirements (offline?). Continuing with what is already installed."
fi

if [ "$1" = "doctor" ]; then
    shift
    exec .venv/bin/python doctor.py "$@"
fi
PYTHONUTF8=1 exec .venv/bin/python launch.py "$@"
