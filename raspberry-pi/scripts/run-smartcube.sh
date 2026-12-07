#!/bin/sh
# Resolve the Raspberry Pi folder, independent of the current directory.
set -eu
project_dir=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd -P)

if [ -n "${SMARTCUBE_PYTHON:-}" ]; then
    python=$SMARTCUBE_PYTHON
elif [ -x "$project_dir/.venv/bin/python" ]; then
    python=$project_dir/.venv/bin/python
else
    python=/usr/bin/python3
fi

cd "$project_dir"
exec "$python" "$project_dir/main.py" "$@"
