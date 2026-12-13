"""The variables of the pages, for mkdocs-macros (module_name of the plugin in mkdocs.yml)."""

from __future__ import annotations

import json
import os
import re
import tomllib
from pathlib import Path
from typing import Any

import yaml

# the root of the repository: this file is docs/mkdocs/variables.py
ROOT = Path(__file__).resolve().parents[2]

# where the files of the repository are shown on GitHub: the links are to main, so that they are right once a change is merged
BLOB = "https://github.com/libmonero/monero-python/blob/main/"

# what a marker of a requirement says, in words
MARKERS = {
    'sys_platform != "win32"': "not on Windows",
    'sys_platform == "win32"': "only on Windows",
    'sys_platform == "darwin"': "only on macOS",
}


def read(path: str) -> str:
    """The text of a file of the repository."""
    return (ROOT / path).read_text(encoding="utf-8")


def find(path: str, pattern: str, flags: int = 0) -> str:
    """The first group of the first match of the pattern in a file: a version that is written in one place only. A file that has changed
    so that the pattern is not found fails the build, instead of a page that has no version."""
    match = re.search(pattern, read(path), re.MULTILINE | flags)
    if match is None:
        raise ValueError(f"{path}: nothing matches {pattern!r}, the page of the dependencies reads it")
    return match.group(1)


def requirements(path: str) -> list[dict[str, str]]:
    """The pinned packages of a requirements file, as name, version and where they are used."""
    packages = []
    for line in read(path).splitlines():
        match = re.match(r"([A-Za-z0-9_.-]+)==([^\s;#]+)\s*(?:;\s*([^#]+?))?\s*(?:#.*)?$", line)
        if match:
            name, version, marker = match.groups()
            packages.append({"name": name, "version": version, "where": MARKERS.get(marker or "", marker or "everywhere")})
    return packages


def shell_array(path: str, name: str) -> list[str]:
    """The words of an array of a shell script, as the packages of apt in bin/install_dependencies_linux.sh."""
    body = find(path, rf"^{name}=\(\n(.*?)^\)", re.DOTALL)
    return [line.strip() for line in body.splitlines() if line.strip() and not line.strip().startswith("#")]


def msys2_pins(path: str) -> dict[str, list[str]]:
    """The packages of the MSYS2 repository that the Windows build installs at an exact version, by group: the lines of
    bin/msys2_pins.txt are `<group> <sha256> <file>`."""
    groups: dict[str, list[str]] = {}
    for line in read(path).splitlines():
        if line.strip() and not line.startswith("#"):
            group, _, file = line.split()
            groups.setdefault(group, []).append(re.sub(r"\.pkg\.tar\.[a-z]+$", "", file))
    return groups


def images() -> list[str]:
    """The images of the containers of the tests, once each, but the one of the dev container, which nothing uses."""
    services = yaml.safe_load(read("tests/docker-compose.yml"))["services"]
    return sorted({service["image"] for name, service in services.items() if name != "dev" and "image" in service})


def cell(entry: Any, values: dict[str, str]) -> tuple[str, list[str]]:
    """What a cell of the table shows, and the names in it that are checked: a list of packages, or a mapping with what to show and the
    packages. A name that starts with ~ is text and not a package."""
    if not entry:
        return "", []
    shown = entry["show"] if isinstance(entry, dict) else None
    names = entry["names"] if isinstance(entry, dict) else entry
    checked = [name for name in names if not name.startswith("~")]
    if shown is not None:
        return f"`{shown}`", checked
    return ", ".join(name[1:].format(**values) if name.startswith("~") else f"`{name}`" for name in names), checked


def table(values: dict[str, str]) -> list[dict[str, str]]:
    """The rows of the table of the dependencies, from dependencies.yml, and what is wrong with them: a package that the file says a system
    installs and its own file does not have, and a package of apt that the script installs and no row has."""
    rows = yaml.safe_load((Path(__file__).parent / "dependencies.yml").read_text(encoding="utf-8"))["rows"]
    apt = set(shell_array("bin/install_dependencies_linux.sh", "build_packages"))
    spec = read("rpm/python3-monero.spec")
    macos = read(".github/workflows/build-macos.yml")
    msys2 = read("README.md") + read("bin/msys2_pins.txt") + read("bin/msys2_pins_i686.txt")
    problems: list[str] = []
    seen: set[str] = set()
    shown = []
    for row in rows:
        cells = {}
        for system in ("debian", "fedora", "homebrew", "msys2"):
            cells[system], names = cell(row.get(system), values)
            for name in names:
                if system == "debian":
                    seen.add(name)
                    found = name in apt
                elif system == "fedora":
                    found = re.search(rf"^BuildRequires:\s+{re.escape(name)}\s*$", spec, re.MULTILINE) is not None
                elif system == "homebrew":
                    found = name in macos
                else:
                    found = re.search(rf"(?<![\w-]){re.escape(name)}(?![\w-])", read("README.md")) is not None or (
                        re.search(rf"^\S+ \S+ {re.escape(name)}-\d", msys2, re.MULTILINE) is not None
                    )
                if not found:
                    problems.append(f"{row['dep']}: {name} is not in the files of {system}")
        shown.append(
            {
                "dep": row["dep"],
                "min": str(row["min"]).format(**values),
                "built": row["built"].format(**values),
                "optional": row["optional"],
                "purpose": row.get("purpose", ""),
                **cells,
            }
        )
    problems += [f"{name} is installed by bin/install_dependencies_linux.sh and is in no row of dependencies.yml" for name in sorted(apt - seen)]
    if problems:
        raise ValueError("docs/mkdocs/dependencies.yml does not match the files of the repository:\n  " + "\n  ".join(problems))
    return shown


def build_options() -> dict[str, Any]:
    """The tables of the page of the build options, from build_options.yml, checked: an option() of CMakeLists.txt that has no row, a name
    that is not in the file that the row says, fail the build."""
    data = yaml.safe_load((Path(__file__).parent / "build_options.yml").read_text(encoding="utf-8"))
    cmake = read("CMakeLists.txt")
    declared = dict(re.findall(r'^option\((\w+) "[^"]*" (ON|OFF)\)', cmake, re.MULTILINE))
    problems: list[str] = []
    options = []
    for row in data["cmake"]:
        name = row["name"]
        if name in declared:
            default = declared[name]
        elif "default" in row and (row.get("external") or re.search(rf"\b{name}\b", cmake)):
            default = row["default"]
        else:
            problems.append(f"{name} is not in CMakeLists.txt, or it is a cache variable with no default in build_options.yml")
            continue
        options.append({"name": name, "default": default, "effect": " ".join(row["effect"].split())})
    problems += [f"option {name} of CMakeLists.txt has no row in build_options.yml" for name in declared if name not in {o["name"] for o in options}]
    variables = []
    for row in data["variables"]:
        for path in row["where"]:
            if not re.search(rf"\b{row['name']}\b", read(path)):
                problems.append(f"{row['name']} is not in {path}")
        variables.append({**row, "where": ", ".join(f"`{path}`" for path in row["where"]), "effect": " ".join(row["effect"].split())})
    if problems:
        raise ValueError("docs/mkdocs/build_options.yml does not match the files of the repository:\n  " + "\n  ".join(problems))
    return {"cmake": options, "variables": variables}


def tasks() -> dict[str, dict[str, Any]]:
    """The tasks of .vscode/tasks.json by label. The file has comments of whole lines and commas before a closing bracket."""
    text = re.sub(r"(?m)^\s*//.*$", "", read(".vscode/tasks.json"))
    text = re.sub(r",(\s*[}\]])", r"\1", text)
    return {task["label"]: task for task in json.loads(text)["tasks"]}


def command_steps(label: str, all_tasks: dict[str, dict[str, Any]], seen: list[str]) -> None:
    """The tasks that a task runs, in order, and then the task: the ones that it depends on first, once each."""
    for dependency in all_tasks[label].get("dependsOn", []):
        if dependency not in seen:
            command_steps(dependency, all_tasks, seen)
    if label not in seen:
        seen.append(label)


def shell_command(command: str) -> str:
    """A command of a task as it is written in a terminal of the root of the repository: the number of jobs is 3, and the && break the line."""
    command = command.replace('"$(./bin/monero_jobs.sh)"', "3").replace("$(./bin/monero_jobs.sh)", "3")
    command = command.replace("${workspaceFolder}", "$PWD")
    # one flag of cmake in a line
    command = re.sub(r" (-D\w+)", r" \\\n    \1", command)
    return command.replace(" && ", " &&\n    ")


def dependencies() -> dict[str, Any]:
    """What the page of the dependencies shows, read from the files where each version is pinned, so that it is the one of the commit."""
    pyproject = tomllib.loads(read("pyproject.toml"))
    pybind11_range = next(r for r in pyproject["build-system"]["requires"] if r.startswith("pybind11"))
    # the numbers that the rows of the table write between braces
    values = {
        "cxx_standard": find("CMakeLists.txt", r"set\(CMAKE_CXX_STANDARD (\d+)\)"),
        "cmake_minimum": find("CMakeLists.txt", r"cmake_minimum_required\(VERSION ([\d.]+)\)"),
        "python_requires": pyproject["project"]["requires-python"],
        "pybind11_range": pybind11_range.removeprefix("pybind11"),
        "python_macos": read(".github/python-version-macos").strip(),
        "expat": find("bin/install_static_deps.sh", r"^expat_version=([\d.]+)"),
        "unbound": find("bin/install_static_deps.sh", r"^unbound_version=([\d.]+)"),
    }
    return {
        "table": table(values),
        "python": {
            "requires": pyproject["project"]["requires-python"],
            "build_system": pyproject["build-system"]["requires"],
            # the range of pybind11 that the module builds with
            "pybind11_range": pybind11_range,
            # the python of the jobs of CI
            "ci": read(".github/python-version").strip(),
            "ci_macos": read(".github/python-version-macos").strip(),
            "ci_docs": find(".github/workflows/docs.yml", r"python-version: '([\d.]+)'"),
        },
        "build_tools": requirements("requirements-build.txt"),
        "test_tools": requirements("tests/requirements.txt"),
        "docs_tools": requirements("docs/mkdocs/requirements.in"),
        "cmake_minimum": find("CMakeLists.txt", r"cmake_minimum_required\(VERSION ([\d.]+)\)"),
        "cxx_standard": find("CMakeLists.txt", r"set\(CMAKE_CXX_STANDARD (\d+)\)"),
        "boost_minimum": find("CMakeLists.txt", r"set\(BOOST_MIN_VER ([\d.]+)\)"),
        "expat": find("bin/install_static_deps.sh", r"^expat_version=([\d.]+)"),
        "unbound": find("bin/install_static_deps.sh", r"^unbound_version=([\d.]+)"),
        "apt_build": shell_array("bin/install_dependencies_linux.sh", "build_packages"),
        # the shared libraries that the module is linked to: the other packages of the list are the tools that the tests use
        "apt_test_libs": [
            package
            for package in shell_array("bin/install_dependencies_linux.sh", "test_packages")
            if package.startswith("lib") and package != "libjson-xs-perl"
        ],
        "msys2": msys2_pins("bin/msys2_pins.txt"),
        "msys2_i686": msys2_pins("bin/msys2_pins_i686.txt"),
        "images": images(),
        "checks": {
            "codespell": find(".github/workflows/checks.yml", r"CODESPELL_VERSION: ([\d.]+)"),
            "actionlint": find(".github/workflows/checks.yml", r"ACTIONLINT_VERSION: ([\d.]+)"),
            "zizmor": find(".github/workflows/checks.yml", r"zizmor==([\d.]+)"),
            "lychee": find("bin/check_links.sh", r"^version=([\d.]+)"),
        },
    }


def define_env(env: Any) -> None:
    """Defines the variables that the pages read."""
    # the commit that the site is built from, in CI: the coverage page links it, the reports of that page are of the same commit. It is read
    # from the environment and not with !ENV in mkdocs.yml, which parses it as YAML: a sha of digits alone, or of digits and one "e", would
    # be a number there
    env.variables["commit"] = os.environ.get("GITHUB_SHA", "")
    # the versions that the page of the dependencies shows, from the files that pin them
    env.variables["deps"] = dependencies()
    # the options and the variables of the build, for the page of the build options
    env.variables["build_options"] = build_options()

    @env.macro
    def source(path: str) -> str:
        """A link to a file of the repository, on main, which opens in a new tab."""
        return f'[`{path}`]({BLOB}{path}){{ target="_blank" rel="noopener" }}'

    @env.macro
    def build_steps(label: str) -> str:
        """The commands that a build task of VS Code runs, with the ones that it depends on first, for a code block of the docs."""
        all_tasks = tasks()
        steps: list[str] = []
        command_steps(label, all_tasks, steps)
        return "\n\n".join(f"# {step}\n{shell_command(all_tasks[step]['command'])}" for step in steps)
