#!/usr/bin/env bash
# The number of jobs that the builds of VS Code (.vscode/tasks.json) run at once, one compiler each, which takes up to 1.5 GB of memory:
#
#   JOBS="$(./bin/monero_jobs.sh)" ./bin/build_monero_cpp.sh
#
# In this order: the number that the button Jobs of VS Code writes in .cache/monero-jobs, the environment variable MONERO_JOBS, 3.
# What is not a whole number above 0 is left out.
set -uo pipefail

root=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
file="$root/.cache/monero-jobs"

jobs=""
if [ -r "$file" ]; then
    read -r jobs < "$file" || true
fi
if ! [[ $jobs =~ ^[1-9][0-9]*$ ]]; then
    jobs=${MONERO_JOBS:-}
fi
if ! [[ $jobs =~ ^[1-9][0-9]*$ ]]; then
    jobs=3
fi
echo "$jobs"
