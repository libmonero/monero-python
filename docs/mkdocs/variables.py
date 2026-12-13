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


def code_lines(path: Path) -> str:
    """The text of a file of a script or a workflow without its comments of whole lines and the files that hashFiles() of a workflow reads
    (the key of a cache): what a comment says about a script, and what changes a key, is not a call."""
    text = re.sub(r"(?m)^\s*(#|//).*$", "", path.read_text(encoding="utf-8", errors="replace"))
    return re.sub(r"hashFiles\([^)]*\)", "", text)


def callers() -> dict[str, list[str]]:
    """What calls each file of bin/, from the files that do: the workflows, the tasks and the buttons of VS Code, the packages and the
    shell scripts of bin/. A mention in a comment is not a call. The names are in the order that the page shows them."""
    names = sorted(path.name for path in (ROOT / "bin").iterdir() if path.is_file())
    sources: list[tuple[str, Path]] = []
    sources += [(path.name, path) for path in sorted((ROOT / ".github" / "workflows").glob("*.yml"))]
    sources += [("VS Code", path) for path in [ROOT / ".vscode" / "tasks.json", *sorted((ROOT / ".vscode" / "extensions").rglob("*.js"))]]
    sources += [("deb package", path) for path in [ROOT / "debian" / "rules", *sorted((ROOT / "debian").glob("*.sh"))]]
    sources += [("rpm package", path) for path in [*sorted((ROOT / "rpm").glob("*.sh")), *sorted((ROOT / "rpm").glob("*.spec"))]]
    sources += [(path.name, path) for path in sorted((ROOT / "bin").glob("*.sh"))]
    found: dict[str, list[str]] = {name: [] for name in names}
    for label, path in sources:
        text = code_lines(path)
        for name in names:
            if label == name or label in found[name]:
                continue
            # a script of bin/ can name its sibling with no folder, the others with bin/
            prefix = r"(?<![\w.-])" if path.parent.name == "bin" else r"bin/"
            if re.search(prefix + re.escape(name) + r"(?!\w)", text):
                found[name].append(label)
    return found


def scripts() -> list[dict[str, Any]]:
    """The groups of scripts of the page of the scripts, from scripts.yml, checked: a file of bin/ that has no row, a row whose file is not
    there, a variable that its script does not read, fail the build. What calls each one is read from the files that do."""
    data = yaml.safe_load((Path(__file__).parent / "scripts.yml").read_text(encoding="utf-8"))
    called = callers()
    problems: list[str] = []
    listed: list[str] = []
    groups = []
    for group in data["groups"]:
        rows = []
        for row in group["scripts"]:
            name = row["name"]
            listed.append(name)
            if name not in called:
                problems.append(f"bin/{name} is in scripts.yml and is not a file")
                continue
            text = read(f"bin/{name}")
            for variable in row.get("env", []):
                if not re.search(rf"\b{variable}\b", text):
                    problems.append(f"bin/{name} does not read {variable}")
            takes = [" ".join(row["args"].split())] if row.get("args") else []
            if row.get("env"):
                takes.append("variables " + ", ".join(f"`{variable}`" for variable in row["env"]))
            rows.append(
                {
                    "path": f"bin/{name}",
                    "what": " ".join(row["what"].split()),
                    "takes": "; ".join(takes),
                    "used_by": ", ".join(f"`{label}`" if "." in label else label for label in called[name]),
                }
            )
        groups.append({"title": group["title"], "intro": " ".join(group["intro"].split()), "rows": rows})
    problems += [f"bin/{name} has no row in scripts.yml" for name in called if name not in listed]
    problems += [f"bin/{name} has more than one row in scripts.yml" for name in sorted(set(listed)) if listed.count(name) > 1]
    if problems:
        raise ValueError("docs/mkdocs/scripts.yml does not match the files of bin/:\n  " + "\n  ".join(problems))
    return groups


def workflow_map(text: str, name: str) -> dict[str, str]:
    """A map of a workflow that is indexed by the release of the matrix: NAME: ${{ fromJSON('{...}')[matrix.release] }}."""
    match = re.search(rf"^\s*{name}: \$\{{\{{ fromJSON\('(\{{[^']*\}})'\)\[matrix\.release\] \}}\}}", text, re.MULTILINE)
    if not match:
        raise ValueError(f"{name} is not a map of the release in the workflow")
    return json.loads(match.group(1))


def packages() -> dict[str, Any]:
    """The releases that the packages are built and tested for, for the page of the packages: the ones of packages.yml, with what the two
    workflows say of each, and checked: a release that the workflows build and the file does not name (or the other way round), the images
    that the two workflows do not have the same, a page that does not name a release, fail the build."""
    names: dict[str, str] = yaml.safe_load((Path(__file__).parent / "packages.yml").read_text(encoding="utf-8"))["releases"]
    build = read(".github/workflows/build-packages.yml")
    test = read(".github/workflows/test-packages.yml")
    folders = workflow_map(build, "PACKAGE_DIR")
    images = workflow_map(build, "DOCKER_IMAGE")
    dists = workflow_map(build, "DIST")
    problems: list[str] = []

    # the lists of the matrix: the rpm releases, the deb ones of a pull request, the deb ones of the rest
    lists = re.search(r"release: \$\{\{ fromJSON\((.*)\) \}\}", build)
    if not lists:
        raise ValueError("the matrix of the release is not in build-packages.yml")
    rpm_list, pull_request_list, deb_list = (json.loads(each) for each in re.findall(r"'(\[[^']*\])'", lists.group(1)))
    # the architectures of the matrix, and what it leaves out
    architectures = re.search(r"^\s*arch: \[([^\]]*)\]", build, re.MULTILINE)
    if not architectures:
        raise ValueError("the architectures are not in build-packages.yml")
    built = [each.strip() for each in architectures.group(1).split(",")]
    excluded = re.findall(r"release: (\w+), arch: (\w+) \}", build)
    # the same of the tests: the deb job has the first list of architectures, the rpm job the second
    tested = [[each.strip() for each in found.split(",")] for found in re.findall(r"^\s*arch: \[([^\]]*)\]", test, re.MULTILINE)]
    test_lists = re.findall(r"release: (?:\$\{\{ fromJSON\((.*)\) \}\}|\[([^\]]*)\])", test)
    if len(tested) != 2 or len(test_lists) != 2:
        raise ValueError("test-packages.yml has no deb job and rpm job with a matrix of the release and of the architecture")
    test_deb = {each for found in re.findall(r"'(\[[^']*\])'", test_lists[0][0]) for each in json.loads(found)}
    test_rpm = {each.strip() for each in test_lists[1][1].split(",")}
    test_images = {**workflow_map(test[: test.index("\n  rpm:")], "DOCKER_IMAGE"), **workflow_map(test[test.index("\n  rpm:") :], "DOCKER_IMAGE")}

    if set(deb_list) | set(rpm_list) != set(images):
        problems.append("the matrix of build-packages.yml and its maps do not have the same releases")
    if set(names) != set(images):
        problems.append(f"packages.yml names {sorted(names)}, build-packages.yml builds {sorted(images)}")
    if test_deb != set(deb_list) or test_rpm != set(rpm_list):
        problems.append("test-packages.yml does not test the releases that build-packages.yml builds")
    if test_images != {key: images[key] for key in test_images}:
        problems.append("test-packages.yml uses another image than build-packages.yml for a release")

    # the pages that name the releases: the first three by what the name of the file has of the release, the last one by its id
    pages = {
        "README.md": read("README.md"),
        "getting_started/installation.md": read("docs/mkdocs/docs/en/getting_started/installation.md"),
        ".github/release-notes.md": read(".github/release-notes.md"),
    }
    tests_page = read("docs/mkdocs/docs/en/tests/index.md")
    rows = []
    for release, name in names.items():
        if release not in images:
            continue
        deb = folders[release] == "debian"
        # what the name of the file has that is of the release: -1<release>1_ of a deb, -1.<dist>. of an rpm
        tag = release if deb else dists[release]
        for page, text in pages.items():
            if tag not in text:
                problems.append(f"{page} does not name {tag} ({name})")
        if release not in tests_page:
            problems.append(f"tests/index.md does not name {release} ({name})")
        rows.append(
            {
                "id": release,
                "name": name,
                "format": "deb" if deb else "rpm",
                "image": images[release],
                "file": f"python3-monero_<version>-1{release}1_<arch>.deb" if deb else f"python3-monero-<version>-1.{dists[release]}.<arch>.rpm",
                "built": ", ".join(each for each in built if (release, each) not in excluded),
                "tested": ", ".join(tested[0 if deb else 1]),
                "untested": ", ".join(each for each in built if (release, each) not in excluded and each not in tested[0 if deb else 1]),
                "pull_requests": release in (pull_request_list if deb else rpm_list),
            }
        )
    if problems:
        raise ValueError("the packages do not match the files of the repository:\n  " + "\n  ".join(problems))
    return {"rows": rows}


def platforms() -> dict[str, Any]:
    """What the page of the supported platforms says that is not about the packages, read from the files that decide it: the Python of the
    wheels, the macOS and the Windows that they are built on, the Python that the package asks for."""
    macos = re.search(r"^\s*os: \[([^\]]*)\]", read(".github/workflows/build-macos.yml"), re.MULTILINE)
    windows = re.findall(r"^\s*- arch: (\w+)$", read(".github/workflows/build-windows.yml"), re.MULTILINE)
    if not macos or sorted(windows) != ["x86", "x86_64"]:
        raise ValueError("the matrices of build-macos.yml and build-windows.yml are not the ones that the page of the platforms describes")
    runners = [each.strip().removeprefix("macos-") for each in macos.group(1).split(",")]
    requires = tomllib.loads(read("pyproject.toml"))["project"]["requires-python"]
    return {
        "python_windows": read(".github/python-version").strip(),
        "python_macos": read(".github/python-version-macos").strip(),
        "macos": " and ".join(runners),
        "requires_python": requires.removeprefix(">="),
    }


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
    # the scripts of bin/, for the page of the scripts
    env.variables["script_groups"] = scripts()
    # the releases that the packages are built for, for the page of the packages
    env.variables["packages"] = packages()
    # the wheels and the Python, for the page of the platforms
    env.variables["platforms"] = platforms()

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
