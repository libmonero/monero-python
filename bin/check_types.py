#!/usr/bin/env python3
"""Checks the types of the Python code of the repository with pyright, as Pylance does in VS Code: the tests, the scripts and the
stubs, with the rules of .vscode/settings.json, which are declared only there. An error or a warning fails it. The module is not
needed, the stubs of src/monero say what it has.

The stubs are checked once more with the oldest Python that the package supports (requires-python of pyproject.toml): the rest runs on
the Python that runs this, and a stub can use what that one has and the oldest has not, as typing.override of Python 3.12.

    ./bin/check_types.sh               # installs what it needs and runs this
    python3 bin/check_types.py         # with tests/requirements.txt and docs/mkdocs/requirements.in installed, as CI does

CI runs it in .github/workflows/checks.yml, with the pyright of docs/mkdocs/requirements.in.
"""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any

ROOT: Path = Path(__file__).resolve().parent.parent
SETTINGS: Path = ROOT / ".vscode" / "settings.json"
PYPROJECT: Path = ROOT / "pyproject.toml"
STUBS: str = "src/monero"
PREFIX: str = "python.analysis."


def read_settings() -> dict[str, Any]:
    """The settings of VS Code, whose JSON has comments on their own lines and can have trailing commas."""
    text: str = re.sub(r"^\s*//.*$", "", SETTINGS.read_text(encoding="utf-8"), flags=re.MULTILINE)
    return json.loads(re.sub(r",(\s*[\]}])", r"\1", text))


def get_oldest_python() -> str:
    """The oldest Python that the package supports, as pyright writes it: "3.10" for requires-python = ">=3.10"."""
    text: str = PYPROJECT.read_text(encoding="utf-8")
    match: re.Match[str] | None = re.search(r'^requires-python\s*=\s*">=\s*(\d+\.\d+)', text, flags=re.MULTILINE)
    if match is None:
        raise SystemExit(f"requires-python of {PYPROJECT} is not a '>=' with a minor version")
    return match.group(1)


def get_config(folder: str, include: str = ".", python_version: str | None = None) -> dict[str, Any]:
    """The configuration of pyright that matches the settings of Pylance, for a file in the given folder: it is written in a
    temporary one, as one in the repository would replace the settings in VS Code. It checks what is in `include`, a path of the
    repository, with the Python of the interpreter that runs pyright, or with `python_version` when it is given."""
    settings: dict[str, Any] = read_settings()

    def path(value: str) -> str:
        return str(ROOT / value.replace("${workspaceFolder}/", ""))

    # pyright ignores the absolute paths of "include" and "exclude"
    def relative(value: str) -> str:
        return os.path.relpath(path(value), os.path.realpath(folder))

    config: dict[str, Any] = {
        "include": [relative(include)],
        "exclude": [relative(p) for p in settings[PREFIX + "exclude"]] + ["**/__pycache__", "**/node_modules"],
        # and the root of the repository, which Pylance searches too: conftest.py imports tests.utils
        "extraPaths": [path(p) for p in settings[PREFIX + "extraPaths"]] + [str(ROOT)],
        "stubPath": path(settings[PREFIX + "stubPath"]),
        "typeCheckingMode": settings[PREFIX + "typeCheckingMode"],
        # the module is compiled, and it is not built to check the types
        "reportMissingModuleSource": "none",
    }
    config.update(settings[PREFIX + "diagnosticSeverityOverrides"])
    if python_version is not None:
        config["pythonVersion"] = python_version
    return config


def check(include: str = ".", python_version: str | None = None) -> tuple[int, int]:
    """Runs pyright on a path of the repository, prints its errors and warnings, one on each line, and gives how many it found and how
    many files it checked. A run that did not report anything exits the script."""
    with tempfile.TemporaryDirectory() as folder:
        (Path(folder) / "pyrightconfig.json").write_text(json.dumps(get_config(folder, include, python_version)), encoding="utf-8")
        command: list[str] = [sys.executable, "-m", "pyright", "--pythonpath", sys.executable, "--outputjson"]
        run = subprocess.run(command, cwd=folder, capture_output=True, text=True)
        try:
            report: dict[str, Any] = json.loads(run.stdout[run.stdout.index("{"):])
        except ValueError:
            print(run.stdout + run.stderr, file=sys.stderr)
            raise SystemExit(2)

    found: int = 0
    for diagnostic in report.get("generalDiagnostics", []):
        if diagnostic["severity"] == "information":
            continue
        # one about a whole file, as a cycle of imports, has no range: it is of its first line, so VS Code lists it too
        start: dict[str, int] = diagnostic["range"]["start"] if "range" in diagnostic else {"line": 0, "character": 0}
        file: Path = Path(diagnostic["file"])
        name: Path = file.relative_to(ROOT) if file.is_relative_to(ROOT) else file
        message: str = " ".join(line.strip() for line in diagnostic["message"].splitlines())
        rule: str = f" ({diagnostic['rule']})" if "rule" in diagnostic else ""
        version: str = f" [Python {python_version}]" if python_version is not None else ""
        print(f"{name}:{start['line'] + 1}:{start['character'] + 1}: {diagnostic['severity']}: {message}{rule}{version}")
        found += 1
    return found, report.get("summary", {}).get("filesAnalyzed", 0)


def main() -> int:
    found, files = check()
    print(f"{files} files checked, {found} errors and warnings")
    # pyright did not check anything: a wrong configuration, which would pass otherwise
    if files == 0:
        return 2

    oldest: str = get_oldest_python()
    stubs_found, stubs = check(STUBS, oldest)
    print(f"{stubs} stubs checked with Python {oldest}, {stubs_found} errors and warnings")
    if stubs == 0:
        return 2
    return 1 if found or stubs_found else 0


if __name__ == "__main__":
    sys.exit(main())
