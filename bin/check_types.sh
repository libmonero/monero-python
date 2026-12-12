#!/usr/bin/env bash
# Checks the types of the Python code as .github/workflows/checks.yml does, with bin/check_types.py. The versions of
# tests/requirements.txt and of docs/mkdocs/requirements.in, which has pyright, are installed in .cache, again when they change.
#
#   ./bin/check_types.sh
set -euo pipefail

root=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
tests="$root/tests/requirements.txt"
docs="$root/docs/mkdocs/requirements.in"

# in a folder of its own, not in a virtual environment: Debian and Ubuntu need python3-venv for one
packages="$root/.cache/types-$(cat "$tests" "$docs" | sha256sum | cut -c1-12)"
if [ ! -f "$packages/.installed" ]; then
    rm -rf "$packages"
    python3 -m pip install --quiet --disable-pip-version-check --target "$packages" -r "$tests" -r "$docs"
    touch "$packages/.installed"
fi

PYTHONPATH="$packages" exec python3 "$root/bin/check_types.py"
