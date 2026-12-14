---
title: VS Code
---
# VS Code

The repository has a configuration for VS Code in [.vscode/](https://github.com/libmonero/monero-python/tree/main/.vscode): tasks
that build and test, a Testing panel that finds the tests and the module, launch configurations that debug the tests in Python and
in the C++ of the module, and the type checking of the tests.

| Page | What it has |
| --- | --- |
| [Testing Panel](testing_panel.md) | running and debugging the tests one by one |
| [Debugging](debugging.md) | the launch configurations, in Python and in the C++ of the module |
| [Type Checking and Coverage](checks.md) | the type checking of the tests, and their coverage in the editor |

## Extensions

VS Code proposes the extensions of `.vscode/extensions.json` when the folder is opened:

| Extension | For |
| --- | --- |
| Python, Python Debugger, Pylance | the tests, their debugging, the type checking |
| C/C++, CMake Tools | the C++ of the bindings, its build and its debugging |
| Container Tools | the containers of the test environment |
| GitHub Actions | the workflows of CI |
| ShellCheck | the scripts of `bin/` |
| Coverage Gutters | the coverage of the tests, in the editor |

The buttons of the status bar are of an extension of the repository, `.vscode/extensions/status-bar-buttons`:

| Button | What it shows |
| --- | --- |
| Build | a menu of two steps, as the one of Visual Studio: **Build**, **Rebuild** or **Clean**, then the variant of the module: **Release** (`build/release/`, the one the tests import), **Debug**, **Coverage**, **Thread sanitizer** or **Wheel** (the wheel of the module, in `wheelhouse/`); the last variant is the first of the list, and Enter chooses **Build**. A build runs the build of monero-cpp first, which only builds what changed. A rebuild is a clean, then a build; a clean removes the objects and the module of the folder of the variant (of the wheel, the wheels and its folder), not monero-cpp (**Terminal → Run Task** has the rebuild and the clean of monero-cpp). A spinning icon while one runs, with `Building`, `Rebuilding` or `Cleaning` and its variant in parentheses, as `Building (coverage)`; a rebuild shows `Cleaning` and then `Building` if VS Code does not tell its task |
| Jobs | the number of compilers that the builds run at once, with a menu that changes it, on Linux and macOS; it is gray while a build runs |
| ccache | the share of hits of the last build, and what ccache has done until now while a build runs, as `ccache 85/101`; yellow if ccache is missing or off, the cache is 90% full, or a folder of the builds does not use it. A click opens a view, see below |
| Memory | on Linux, only while a build runs: the memory that is available, every 2 seconds, yellow under 20% of the memory of the machine and red under 10%, with the swap that is used in the tooltip; a click does nothing. The first time that it is red, a popup says it and asks whether to stop the build or to change the jobs |
| Docker | **Setup Docker** when the network of the integration tests is down and **Stop Docker** when it is up, also when `docker compose` is run from a terminal; a warning icon, with their names in the tooltip, when some of its services do not run |
| Docs | **Build Docs**, which runs `docs: serve`; a spinning icon while the site is built and **Stop Docs** once it is served, whose click asks whether to open the site in the browser or to stop it |
| Unit Tests, Integration Tests | a menu of the areas of the tests, with the name of the one that runs next to the spinning icon; the integration ones are `All`, `Daemon`, `Wallet`, `Wallet RPC`, `Wallet Full`, `Wallet Keys` (which needs no docker) and `RPC Connection`. Both end with `Thread Sanitizer`, the tests on the module of `build/tsan/`, and the unit tests with `Coverage`, the tests on the module of `build/coverage/` with the report of the coverage: when it ends, the popup has **Open Coverage**, and the **Coverage** button appears (see below). It shows `coverage/coverage.xml` in the editor too, if Coverage Gutters is installed |
| Coverage | once `coverage/html/index.html` exists: it opens the coverage report in VS Code, in a tab of the Simple Browser. It is gray while the coverage task runs, and it shows when the report was made in its tooltip |
| Setup Venv, Cleanup Venv | **Setup Venv** while there is no `.venv`, **Cleanup Venv** once there is, also when a terminal makes or removes it |
| Cleanup Test Environment | runs `tests: cleanup environment` |
| Lint | a menu that runs `lint: links`, `lint: spelling`, `lint: workflows`, `lint: types`, `lint: bindings` or `lint: examples` |

While a task of `.vscode/tasks.json` runs, the buttons of the other tasks are gray and do nothing, so that two of them do not work
at once; their tooltip says what they wait for. The server of the docs makes them wait only while it builds the site. A task run
from **Terminal → Run Task**, or from a launch configuration, does not wait.

It also shows as popups what a lint task finds: one for each of the first three problems, with a button that opens it, and one
for the others, which opens **Problems**. The redirects of the links are a popup of warning, and the terminal shows where each one goes
(`./bin/check_links.sh -vv`). A hint of lychee is a popup of warning too: the task keeps a copy of its output in
`.cache/lint-links.log` for them.

At the end of a build task or of a test task it shows a popup with the result and the time, if it failed or took more than 30 seconds,
and after `build: monero-python` it reads the tests of the **Testing** panel again. The popup of a build also says what ccache did
(`ccache: 92 hits, 8 misses (92%), 6 not cached`, from the counters of `ccache --print-stats` at the start and at the end, so
the cache is not reset) and the lowest memory that was available while it ran, to choose the **Jobs**; the tooltip of **Build** keeps
the line of ccache of the last build. The sources that use the precompiled header of the bindings are the ones that are not
cached. The popup of a test task that failed has a button, **Rerun failed**, which runs `tests: rerun failed`.

The button of a task that failed is red, and its tooltip names the task, until another task of the button ends or the one that failed
runs again. The menus of Build, Unit Tests, Integration Tests and Lint put the last choice first, so that Enter repeats it, and the
tooltip of the button names it. **Cleanup Venv** and **Cleanup Test Environment** ask before they remove anything.

The view of **ccache** answers whether it is used and what it does:

- **Where it is used**: for each folder of the builds that exists (`build/release/`, `build/debug/`, `build/coverage/`, `build/tsan/`, the ones of
  monero-cpp and of monero-project) whether the rules that compile its sources run ccache, read from the generated `build.make`, and why
  not: `USE_CCACHE` off in its `CMakeCache.txt`, or the precompiled header, whose sources ccache does not cache. The build tasks of the
  module configure it with `-DUSE_CCACHE=ON`, because CMake keeps the choice in the cache of the folder: a build made once with it off
  would go on without it.
- **The cache**: the hit rate of the whole cache, its size against the maximum, its files, and the sources that were not cached.
- **The last builds**: the last 20 builds of this workspace that compiled something, with their hits, misses and sources not cached, in a
  bar and in figures.
- The buttons **Clean up** (`ccache --cleanup`), **Zero statistics** (`ccache --zero-stats`), **Clear cache** (`ccache --clear`) and
  **Full report** (`ccache --show-stats -vv`, in the Output). The cache is the one of the user, shared with other projects: zeroing and
  clearing ask first. The actions wait while a build runs.

VS Code does not install it on its own: run **Extensions: Show Recommended Extensions** and install it from
**Workspace Recommendations**. It needs a trusted folder.

## First setup

From **Terminal → Run Task**:

1. `setup: system dependencies`: the packages of apt that the build needs (`bin/install_dependencies_linux.sh`).
2. `setup: venv`: the virtual environment `.venv`, with the tools of the build, of the tests and of the docs
   (`bin/setup_venv.sh`). VS Code uses it as the interpreter of the folder on its own.
3. `build: monero-python`: monero-project and monero-cpp, then the module in `build/release/`; the default build task (**Ctrl+Shift+B**). The
   first time it builds monero-project and monero-cpp from scratch, which takes long: after that it builds only what changed.

## Tasks

| Task | What it does |
| --- | --- |
| `build: monero-python` | builds monero-cpp first, then the module in `build/release/`, with the precompiled header of the bindings (`USE_PCH`), which makes their compile faster and takes about 0.9 GB there, and with `-O1` instead of `-O3` (`BINDINGS_O1`), which makes the module compile in about 25% less CPU time and run its python-to-C++ glue a little slower. The first build after a change of these flags compiles the whole module again |
| `build: monero-python module (debug)` | builds monero-cpp first, then monero-project with its symbols (`build: monero-project (debug)`, in its `build/debug/`) and monero-cpp with its symbols (`build: monero-cpp with debug info`), then the module with the symbols and no optimization, in `build/debug/`, linked with that monero-project, for the debugger of C++, also with the precompiled header |
| `build: monero-python module (coverage)` | builds monero-cpp with the coverage first (`build: monero-cpp (coverage)`), then the module the same way, as CI does on Linux, in `build/coverage/`: [Local Coverage](../running/coverage.md) says how to run the tests on it |
| `build: monero-python module (thread sanitizer)` | builds monero-project and monero-cpp with ThreadSanitizer first (`build: monero-cpp (thread sanitizer)`, in `build/tsan/` of monero-project and in `build/tsan-monero-cpp/`), then the module, in `build/tsan/`: [Thread Sanitizer](../running/thread-sanitizer.md) says how to run the tests on it. The first build takes hours |
| `build: monero-python wheel` | builds monero-cpp first, then the wheel of the module for the Python of the environment (the `.venv`) with `bin/build_wheel.sh`, as CI builds the ones of a release: in `build/wheel/`, without link-time optimization, and repaired with the tool of the system, so that the libraries that the module links are in the wheel: auditwheel on Linux (the tag is the one of the glibc of the machine, so a wheel that runs on others is built on an old one: CI does it on Ubuntu 22.04), delocate on macOS, delvewheel on Windows (in an MSYS2 shell). The tools are in `requirements-build.txt`, which `setup: venv` installs: without the one of the system the task stops before it compiles. The wheel is written to `wheelhouse/` |
| `clean: monero-python module` | `cmake --build build/release --target clean`: the objects, the precompiled header and the module of `build/release/`; a folder that is not there is not an error. monero-cpp is not cleaned |
| `clean: monero-python module (debug)`, `(coverage)`, `(thread sanitizer)` | the same for `build/debug/`, `build/coverage/` and `build/tsan/` |
| `clean: monero-python wheel` | removes `wheelhouse/` and `build/wheel/` |
| `rebuild: monero-python` | `clean: monero-python module`, then `build: monero-python`: build/release/ from scratch. monero-cpp is built first as always, only if it changed |
| `rebuild: monero-python module (debug)`, `(coverage)`, `(thread sanitizer)` | the same for `build/debug/`, `build/coverage/` and `build/tsan/`, with their `clean:` tasks |
| `rebuild: monero-python wheel` | `clean: monero-python wheel`, then `build: monero-python wheel` |
| `clean: monero-cpp` | the objects and libraries of monero-project and of monero-cpp. Not in the menu of **Build**: it is rarely needed, and a build already makes again what changed, also after a change of the flags |
| `rebuild: monero-cpp` | `clean: monero-cpp`, then `build: monero-cpp`: with ccache mostly hits, without it hours. Not in the menu either. The module links it again at its next build |
| `build: monero-cpp` | monero-project and monero-cpp: the builds of the module run it first, and it builds only what changed |
| `build: monero-cpp (coverage)` | monero-cpp with the coverage of gcov: the build of the module with the coverage runs it first |
| `build: monero-cpp (thread sanitizer)` | monero-project and monero-cpp with ThreadSanitizer, in folders of their own: the build of the module with it runs it first |
| `build: monero-project (debug)` | monero-project with its symbols, in `build/debug/` of its folder, to step into `wallet2` and epee: the build of the module for the debugger runs it |
| `build: monero-cpp with debug info` | monero-cpp with its symbols, to step into it: the build of the module for the debugger runs it. The type of build stays in the cache of monero-cpp, so the other builds keep it |
| `setup: submodules` | `git submodule update --init --recursive`, after a `git pull` that moves the submodules: then build monero-cpp again |
| `tests: setup docker` | starts the network of the integration tests |
| `tests: build and setup docker` | builds the module, then starts the network |
| `tests: integration` | builds the module, starts the network, then runs `pytest -m integration` |
| `tests: stop docker` | stops the network and removes its volumes |
| `tests: unit` | `pytest -m unit` |
| `tests: rerun failed` | `pytest --lf`: the tests that failed in the last run of pytest, which the popup of a failed test task runs |
| `tests: unit (thread sanitizer)` | `pytest -m unit` on the module of `build/tsan/`, which fails if ThreadSanitizer reported a race |
| `tests: integration (thread sanitizer)` | builds that module, starts the network, then runs `pytest -m integration` on it, under the sanitizer |
| `tests: unit (coverage)` | `bin/pytest_coverage.sh -m unit`: the unit tests on the module of `build/coverage/` (built before by `build: monero-python module (coverage)`), and the HTML reports of the coverage of the tests, of the bindings and of monero-cpp in `coverage/html/`, which the **Coverage** button opens; `coverage/coverage.xml` is the one of the tests, for Coverage Gutters. On Windows the coverage of the tests only, on the module of `build/` |
| `lint: workflows` | actionlint and zizmor on the workflows, with the versions of CI; it uses the shellcheck of the `.venv` (`setup: venv`), or the one of the `PATH` |
| `lint: links` | lychee on the links to the web of the docs, the stubs and the README, with the version of CI |
| `lint: examples` | the code of the docs and of the README against the stubs: the errors show in **Problems** |
| `lint: spelling` | codespell on the files of git, with the version of CI: the typos show in **Problems** |
| `lint: bindings` | builds the module, then `bin/lint_bindings.py` on it: the signatures of pybind11 against what stubgen makes of them and against the stubs, as CI does after the Linux build. The signatures are the ones of pybind11 2.13.6, the version of CI and of the `.venv` |
| `lint: types` | pyright on the tests, the scripts and the stubs, with the rules of the editor and the version of CI: the errors show in **Problems** |
| `docs: serve` | the docs at `http://127.0.0.1:8000`, built again at every change |
| `docs: build` | the docs, strict as in CI |

The build tasks run 3 compilers at once, at a low priority. The button **Jobs** changes their number, as 1 on a machine with little
memory: its menu lists the numbers with the memory that they take at most, and warns of the ones that can take more than the memory of the
machine. The choice is written in `.cache/monero-jobs`, which git ignores, and applies from the next build, with no reload. The popup of the
low memory during a build has a button for it too. The tasks ask `bin/monero_jobs.sh` for the number, which takes the first of these:

1. the file `.cache/monero-jobs`, that is the button;
2. the environment variable `MONERO_JOBS`, for instance in your user settings:

    ```json
    "terminal.integrated.env.linux": { "MONERO_JOBS": "1" }
    ```

3. 3.

**Default** in the menu removes the file. The builds of CMake Tools have their own number, `cmake.parallelJobs` in `.vscode/settings.json`,
and the tasks of Windows run 3 jobs.

What the build, the tests, the docs and the lint find goes to **Problems**, and to the counter of errors and warnings of the status
bar: an error of the compiler, a test that fails, a wrong example or reference of the docs, a typo, a broken link, each one with a
link to its file.
