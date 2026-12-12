---
title: Type Checking and Coverage
---
# Type Checking and Coverage

What the editor shows of the tests, besides running them.

## Type checking

Pylance checks the tests in strict mode, with more rules than strict (`.vscode/settings.json`), and shows the errors of every file in
**Problems**, not only of the open ones. It reads the types of the module from its stubs in `src/monero`, and the helpers of the tests
from `tests/`. An error in Problems is one that the change brings: the code of the repository has none.

CI checks the same with pyright (`checks.yml`), which reads the rules from `.vscode/settings.json`. The task `lint: types`, or
`./bin/check_types.sh` in a terminal, runs it on your machine. It checks the stubs once more as the oldest Python that the package
supports (`requires-python` of `pyproject.toml`) would read them: a stub can not use what only a newer Python has, as `typing.override`
of Python 3.12, which `typing_extensions` has for all of them.

## Coverage

Build the module with the coverage (**Build → Coverage** of the status bar, which builds monero-cpp with it first), then run the unit
tests on it (**Unit Tests → Coverage**, the task `tests: unit (coverage)`). When it ends, a popup says so, with two buttons: **Open
Coverage** shows the report in a tab of VS Code, and **Open in Browser** in the browser of the system. The **Coverage** button of the
status bar, which shows while the report exists, opens it again later.

The report is the page `coverage/html/index.html`, which links one report for each of the tests (`tests/`, with coverage.py), of the
bindings (`src/cpp`) and of monero-cpp, with the share of lines of each; the last one is there only if monero-cpp was built with the
coverage too, as the build of the module does. [Local Coverage](../running/coverage.md) has the commands behind it, and how to add the
integration tests to the same report.

The task writes `coverage/coverage.xml` too. With Coverage Gutters, **Coverage Gutters: Display Coverage** (or **Watch**) colors the lines of the
tests that the run covered, in the editor.
