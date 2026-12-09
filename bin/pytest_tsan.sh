#!/usr/bin/env bash
# Runs pytest with the module built with ThreadSanitizer (ENABLE_TSAN, in build-tsan/), and fails if the sanitizer reported a race:
#
#   ./bin/pytest_tsan.sh -m unit
#   ./bin/pytest_tsan.sh -m integration tests/wallet
#
# Everything after the name is given to pytest. See "Thread Sanitizer" in the docs. Linux only.
#
#   PYTHON      the interpreter, .venv/bin/python if there is one, else python3
#   BUILD_DIR   the folder of the module, build-tsan by default
#   TSAN_OPTIONS  what the sanitizer is run with, added to the defaults below
#
# What it does that a plain pytest would not:
#   - Python is not built with the sanitizer, so the runtime of it is loaded before Python (LD_PRELOAD), and only for Python: the
#     sanitizer stops at a start with the address randomization of the kernel, so that is off for the process (setarch -R), which the
#     processes that it starts inherit
#   - pytest keeps what a test that passes prints, and the sanitizer writes to the descriptor of the error output: the reports go to
#     files, test_logs/tsan.<pid>, and are counted at the end
set -uo pipefail

root=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
cd "$root" || exit 1

build_dir=${BUILD_DIR:-build-tsan}
if [ -z "${PYTHON:-}" ]; then
    if [ -x .venv/bin/python ]; then PYTHON=.venv/bin/python; else PYTHON=python3; fi
fi

if ! ls "$build_dir"/*.so > /dev/null 2>&1; then
    echo "no module in $build_dir/: build it with 'build: monero-python module (thread sanitizer)' of VS Code, see \"Thread Sanitizer\" in the docs" >&2
    exit 1
fi

# gcc prints the name as it is when it does not find the file
libtsan=$("${CC:-gcc}" -print-file-name=libtsan.so)
case $libtsan in
    /*) ;;
    *) echo "libtsan not found: it comes with gcc (libgcc-*-dev on Debian and Ubuntu, libtsan on Fedora)" >&2; exit 1;;
esac
if ! command -v setarch > /dev/null 2>&1; then
    echo "setarch not found (util-linux): the sanitizer does not start with the address randomization on" >&2
    exit 1
fi

mkdir -p test_logs
rm -f test_logs/tsan.*

# second_deadlock_stack: both stacks of a lock order report. The history is what it can look back for the first stack of a race
tsan_options="log_path=$root/test_logs/tsan second_deadlock_stack=1 history_size=4 ${TSAN_OPTIONS:-}"

setarch "$(uname -m)" -R env LD_PRELOAD="$libtsan" TSAN_OPTIONS="$tsan_options" PYTHONPATH="$root/$build_dir${PYTHONPATH:+:$PYTHONPATH}" \
    "$PYTHON" -m pytest "$@"
status=$?

# one report per race, written by the process that saw it; and the errors of the sanitizer itself, which are not races: a process that
# it could not run in (it needs a lot of address space, so a limit on it, as the tests of the malicious server set, stops it)
reports=$(cat test_logs/tsan.* 2> /dev/null | grep -c "WARNING: ThreadSanitizer") || true
errors=$(cat test_logs/tsan.* 2> /dev/null | grep -c -E "(ERROR|FATAL): ThreadSanitizer") || true
echo
if [ "$reports" -gt 0 ]; then
    echo "ThreadSanitizer: $reports race report(s), in test_logs/tsan.*"
    grep -h "^SUMMARY: ThreadSanitizer" test_logs/tsan.* | sort | uniq -c | sort -rn
fi
if [ "$errors" -gt 0 ]; then
    echo "ThreadSanitizer: $errors error(s) of the sanitizer itself, in test_logs/tsan.*"
    grep -h -E "(ERROR|FATAL): ThreadSanitizer" test_logs/tsan.* | sed 's/^==[0-9]*==//' | sort | uniq -c | sort -rn
fi
if [ "$reports" -eq 0 ] && [ "$errors" -eq 0 ]; then
    echo "ThreadSanitizer: no reports"
elif [ "$status" -eq 0 ]; then
    status=1
fi
exit "$status"
