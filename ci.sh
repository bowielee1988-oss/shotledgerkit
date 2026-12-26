#!/bin/sh
set -eu
cd "$(dirname "$0")"
python="${PYTHON:-python3}"
"$python" --version
"$python" -m unittest discover -s tests
"$python" -I shotledgerkit.py check examples/lantern/project.json
