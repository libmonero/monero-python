---
title: Local Coverage
---
# Local Coverage

The coverage on your machine, as CI makes it. The reports of CI are on the [Coverage](../../coverage.md) page.

The coverage of the Python code of the tests, as in CI:

```bash
pytest -m unit --cov=tests --cov-report=html:coverage_tests_html
pytest -m unit --cov=tests --cov-report=term:skip-covered       # the files that are not fully covered, in the console
pytest -m unit --cov=tests --cov-report=xml:coverage/coverage.xml   # for the editor (Coverage Gutters)
```

The coverage of the C++ of the bindings and of monero-cpp needs both built with it:

```bash
COVERAGE=ON ./bin/build_monero_cpp.sh
cmake -B build/release -DENABLE_COVERAGE=ON -Dpybind11_DIR="$(python3 -m pybind11 --cmakedir)"
cmake --build build/release
pytest -m unit
```

In VS Code the task `build: monero-python module (coverage)` builds monero-cpp with the coverage (`build: monero-cpp (coverage)`) and then the
module with it in `build/coverage/`, which leaves `build/release/` as it is. monero-cpp has one build folder, so the next build without the coverage
builds it again. Run the tests with `PYTHONPATH=build/coverage pytest -m unit`, and give `lcov` the folders as in the commands below, with
`build/coverage` where they say `build/release`.

## The reports in one command

`bin/pytest_coverage.sh` runs pytest on the module of `build/coverage/`, with what you give it, and makes the three reports with the commands
below (`bin/capture_coverage.sh` is the one of CI) in `coverage/html/`:

```bash
./bin/pytest_coverage.sh -m unit
./bin/pytest_coverage.sh -m integration tests/wallet      # needs the network of docker, see Setup
KEEP=1 ./bin/pytest_coverage.sh -m integration            # adds the run to what the earlier ones covered
```

`coverage/html/index.html` links the report of the tests, the one of the bindings and, if monero-cpp was built with the coverage, the one of
monero-cpp, each with its share of lines. Without `KEEP=1` a run starts from nothing, and with it the unit tests and then the integration
ones are in one report, as in CI. `coverage/coverage.xml` is the one of the tests, for the editor (Coverage Gutters); the lcov tracefiles (`coverage.info`, `coverage_monero_cpp.info`) are in `coverage/` too. `PYTHON` and `BUILD_DIR` are the
interpreter and the folder of the module, if they are not the `.venv` and `build/coverage`. It needs `lcov`, which has `genhtml`.

The reports of the C++ show the sources as they were when the module was built: after a change in them, build the module again (the script
says so when it is older than its sources, and `genhtml` stops at a file that is not there any more).

In VS Code, **Unit Tests → Coverage** runs it for the unit tests, and its popup and the **Coverage** button of the status bar open the page in
a tab of the editor, see [Type Checking and Coverage](../vscode/checks.md#coverage).

## The commands, one by one

The reports, with the commands of CI (`lcov` and `genhtml` are in the `lcov` package of apt). The bindings:

```bash
mkdir -p coverage
lcov --capture --directory build/release --output-file coverage/coverage_full.info \
    --ignore-errors mismatch,mismatch,inconsistent,source,source,gcov,gcov
lcov --remove coverage/coverage_full.info '/usr/*' '*/external/*' '*/pybind11/*' --output-file coverage/coverage.info \
    --ignore-errors unused,unused
genhtml coverage/coverage.info --output-directory coverage_bindings_html
```

monero-cpp:

```bash
lcov --capture --directory external/monero-cpp/build --directory build/release --output-file coverage/coverage_monero_cpp_full.info \
    --ignore-errors mismatch,mismatch,inconsistent,source,source,gcov,gcov
lcov --extract coverage/coverage_monero_cpp_full.info '*/monero-cpp/src/*' --output-file coverage/coverage_monero_cpp.info \
    --ignore-errors unused,unused
genhtml coverage/coverage_monero_cpp.info --output-directory coverage_monero_cpp_html
```

Every file and folder that starts with `coverage` is ignored by git, and so is the folder `coverage/`. The reports of CI are on the [Coverage](../../coverage.md) page.
