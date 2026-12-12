#!/usr/bin/env bash
# Runs pytest on the module built with the coverage (ENABLE_COVERAGE, in build/coverage/), and makes the HTML reports of what the run covered
# in coverage_html/, from the same tracefiles that CI merges (bin/capture_coverage.sh):
#
#   ./bin/pytest_coverage.sh -m unit
#   ./bin/pytest_coverage.sh -m integration tests/wallet
#
# Everything after the name is given to pytest. See "Local Coverage" in the docs.
#
#   PYTHON      the interpreter, .venv/bin/python if there is one, else python3
#   BUILD_DIR   the folder of the module, build/coverage by default
#   KEEP        1 adds the run to what the earlier ones covered, as the unit tests and then the integration ones in a report; by default each
#               run starts from nothing
#
# coverage_html/index.html links the reports, each one in a folder of its own:
#
#   tests/        the Python code of the tests, with coverage.py
#   bindings/     the C++ code of the bindings, with gcov and lcov
#   monero-cpp/   the C++ code of monero-cpp, when it was built with the coverage too: the build of the module with the coverage does it, and
#                 the next build without it builds monero-cpp again
#
# coverage/coverage.xml, for the editor (Coverage Gutters), has the coverage of the tests; the tracefiles of lcov are in coverage/ too. The exit code is the one of pytest, or 3 if the tests
# passed and the reports could not be made.
set -uo pipefail

root=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
cd "$root" || exit 1

build_dir=${BUILD_DIR:-build/coverage}
monero_cpp_dir=external/monero-cpp/build
out=coverage_html
if [ -z "${PYTHON:-}" ]; then
    if [ -x .venv/bin/python ]; then PYTHON=.venv/bin/python; else PYTHON=python3; fi
fi

if ! ls "$build_dir"/*.so > /dev/null 2>&1; then
    echo "no module in $build_dir/: build it with 'build: monero-python module (coverage)' of VS Code, see \"Local Coverage\" in the docs" >&2
    exit 1
fi

# the lines of the C++ reports are the ones of the sources when the module was built: a source that changed since is not what they say, and
# genhtml stops at a file that is not there any more
stale=0
module=$(ls "$build_dir"/*.so | head -n 1)
if [ -n "$(find src/cpp external/monero-cpp/src CMakeLists.txt -newer "$module" -print -quit 2> /dev/null)" ]; then
    stale=1
    echo "the module of $build_dir/ is older than its sources: the tests run on the old code, and the report of the C++ may not match the lines" >&2
    echo "(build it again with 'build: monero-python module (coverage)')" >&2
fi

# the counters of gcov add up from run to run: without KEEP the report is the one of this run
cov_args=(--cov=tests)
if [ "${KEEP:-0}" = 1 ]; then
    cov_args+=(--cov-append)
else
    find "$build_dir" "$monero_cpp_dir" -name '*.gcda' -delete 2> /dev/null
    rm -rf "$out"
fi
mkdir -p coverage

PYTHONPATH=$build_dir "$PYTHON" -m pytest "${cov_args[@]}" --cov-report=xml:coverage/coverage.xml --cov-report="html:$out/tests" \
    --cov-report=term:skip-covered "$@"
status=$?

# 2 and more: pytest did not run the tests (interrupted, an error of its own, a usage error, none collected)
if [ "$status" -gt 1 ]; then
    exit "$status"
fi

rows=""
add_row() {
    # name, folder, what it measures, the share of lines
    rows+="<tr><td><a href=\"$2/\">$1</a></td><td>$3</td><td class=\"n\">${4:-?}</td></tr>"$'\n'
}

lines_of() {
    lcov --summary "$1" 2>&1 | sed -n 's/.*lines\.*: *\([0-9.]*%\).*/\1/p' | head -n 1
}

make_reports() {
    local percent
    percent=$("$PYTHON" -m coverage report --format=total --precision=1 2> /dev/null)
    add_row Tests tests "the Python code of the tests (<code>tests/</code>), with coverage.py" "${percent:+$percent%}"

    if ! command -v lcov > /dev/null 2>&1 || ! command -v genhtml > /dev/null 2>&1; then
        echo "lcov and genhtml are not installed: the reports of the C++ need the lcov package of apt" >&2
        return 1
    fi

    # monero-cpp keeps its counters in its own build folder, which has them only if it was built with the coverage and the tests ran on it
    local monero_cpp=1
    if [ -z "$(find "$monero_cpp_dir" -name '*.gcda' -print -quit 2> /dev/null)" ]; then
        monero_cpp=0
        echo "monero-cpp has no coverage: it was built without it, so the report of its code is left out" >&2
        echo "(the task 'build: monero-cpp (coverage)' builds it with it, and the tests have to run again)" >&2
    fi

    BUILD_DIR=$build_dir SKIP_MONERO_CPP=$((1 - monero_cpp)) ./bin/capture_coverage.sh || return 1

    local ignore=mismatch,inconsistent,source,corrupt
    if ! genhtml coverage/coverage.info --output-directory "$out/bindings" --ignore-errors "$ignore" --title "monero-python bindings"; then
        [ "$stale" = 1 ] && echo "genhtml stopped, as the module is older than its sources: build it again and run the tests again" >&2
        return 1
    fi
    add_row Bindings bindings "the C++ code of the Python bindings (<code>src/cpp</code>), with gcov and lcov" "$(lines_of coverage/coverage.info)"
    if [ "$monero_cpp" = 1 ]; then
        genhtml coverage/coverage_monero_cpp.info --output-directory "$out/monero-cpp" --ignore-errors "$ignore" --title "monero-cpp" || return 1
        add_row monero-cpp monero-cpp "the C++ code of monero-cpp (<code>external/monero-cpp/src</code>)" "$(lines_of coverage/coverage_monero_cpp.info)"
    fi
}

make_index() {
    local commit command
    # the arguments of pytest, as text of the page
    command=$(printf '%s' "./bin/pytest_coverage.sh $*" | sed 's/&/\&amp;/g; s/</\&lt;/g; s/>/\&gt;/g')
    if commit=$(git rev-parse --short HEAD 2> /dev/null); then
        git diff --quiet --ignore-submodules HEAD 2> /dev/null || commit+=" and the changes that were not committed"
    else
        commit=unknown
    fi
    cat > "$out/index.html" << EOF
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>monero-python coverage</title>
<style>
  :root { color-scheme: light dark; }
  body { font-family: sans-serif; margin: 2em auto; max-width: 56em; padding: 0 1em; }
  table { border-collapse: collapse; width: 100%; }
  th, td { text-align: left; padding: .5em .8em; border-bottom: 1px solid #8884; }
  td.n, th.n { text-align: right; white-space: nowrap; }
  p { opacity: .75; }
</style>
</head>
<body>
<h1>monero-python coverage</h1>
<p>Made on $(date '+%Y-%m-%d %H:%M') from $commit, by <code>$command</code>.</p>
<table>
<tr><th>Report</th><th>What it measures</th><th class="n">Lines</th></tr>
$rows
</table>
</body>
</html>
EOF
}

mkdir -p "$out"
if make_reports && make_index "$@"; then
    echo "coverage report: $root/$out/index.html"
else
    echo "the coverage reports could not be made" >&2
    # the tests that failed are what the exit code says; the reports that were made are there still
    make_index "$@" 2> /dev/null
    [ "$status" -eq 0 ] && status=3
fi
exit "$status"
