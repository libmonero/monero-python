---
title: Build Options
---
# Build Options

How the module is built, in which folders, with which options of CMake and which variables of the scripts. The defaults and the commands
are read from `CMakeLists.txt`, the scripts and `.vscode/tasks.json` when the site is built, and a name that is not there any more fails the
build of the site.

A build is three things, in this order, and the second and the third need the one before:

1. **monero-project**, as static libraries, by `./bin/build_monero_cpp.sh monero-project`. It is by far the longest one: hours the first
   time, and with ccache the next ones are mostly hits.
2. **monero-cpp**, as a static library, by `./bin/build_monero_cpp.sh monero-cpp`; with no argument the script does both.
3. **The module**, by the `CMakeLists.txt` of the root: `cmake -B build/release` and `cmake --build build/release`.

The [dependencies](dependencies.md) come first, and [the steps of each system](build_linux_macos.md) are in their own pages. When a build
fails, see [Build Troubleshooting](build_troubleshooting.md).

## The folders

Each variant of the build has a folder of its own, so that building one does not touch the others:

```text
build/
├── release/            the module: what PYTHONPATH points to
├── debug/              the module for the debugger of C++
├── coverage/           the module with gcov
├── tsan/               the module with ThreadSanitizer
└── tsan-monero-cpp/    monero-cpp with ThreadSanitizer
external/monero-cpp/
├── build/              monero-cpp, for all the variants but the last
└── external/monero-project/build/
    ├── release/        monero-project, optimized
    ├── debug/          monero-project, optimized and with the symbols
    └── tsan/           monero-project with ThreadSanitizer
coverage/               the data and the reports of the coverage: not a build, see Local Coverage
```

| Variant | Module | monero-cpp | monero-project | For |
| --- | --- | --- | --- | --- |
| Release | `build/release` | `external/monero-cpp/build` | `build/release` | the tests, and everyday use |
| Debug | `build/debug` | `external/monero-cpp/build`, as `RelWithDebInfo` | `build/debug` | the debugger of C++: it steps into monero-cpp and monero-project |
| Coverage | `build/coverage` | `external/monero-cpp/build`, with gcov | `build/release` | [Local Coverage](../tests/running/coverage.md) |
| Thread sanitizer | `build/tsan` | `build/tsan-monero-cpp` | `build/tsan` | [Thread Sanitizer](../tests/running/thread-sanitizer.md) |

monero-cpp has **one** build folder for three of the variants, so the next build with another one of them (with gcov, with the symbols, or
none) configures it again and compiles it again. The folders of monero-project and of the module do not have that: that is why they are
apart. `build/` is ignored by git, and so is `coverage/`.

## Building a variant

These are the commands that the tasks of VS Code run, as a terminal runs them from the root of the repository: with 3 jobs (`JOBS`, one
compiler each) and a low priority (`nice`), so that the machine stays usable. Use fewer jobs if the compiler is killed, see
[Build Troubleshooting](build_troubleshooting.md#the-compiler-is-killed).

The **release** build, the one that the tests import:

```bash
{{ build_steps("build: monero-python") }}
```

The **debug** build, for the debugger of C++:

```bash
{{ build_steps("build: monero-python module (debug)") }}
```

The **coverage** build:

```bash
{{ build_steps("build: monero-python module (coverage)") }}
```

The **thread sanitizer** build, whose monero-project takes hours the first time:

```bash
{{ build_steps("build: monero-python module (thread sanitizer)") }}
```

The plain build of the README, with the defaults of the table below (`Release`, with link-time optimization and `-O3`), is
`cmake -B build/release && cmake --build build/release`.

## The options of CMake

`cmake -B <folder> -D<name>=<value>`, for the module:

| Option | Default | What it does |
| --- | --- | --- |
{% for option in build_options.cmake -%}
| `{{ option.name }}` | {{ option.default }} | {{ option.effect }} |
{% endfor %}

## The variables of the scripts

`VARIABLE=value ./bin/script`, or in the environment of the build:

| Variable | Default | What it does | Read by |
| --- | --- | --- | --- |
{% for variable in build_options.variables -%}
| `{{ variable.name }}` | {{ variable.default }} | {{ variable.effect }} | {{ variable.where }} |
{% endfor %}

## What each kind of build uses

| Build | Link-time optimization | `-O1` | Precompiled header | Notes |
| --- | --- | --- | --- | --- |
| `cmake -B build/release` by hand | yes | no | no | `Release`, as the README has it |
| The tasks of VS Code | no | yes | yes | not on Windows, where they are not tried |
| A wheel of Windows or macOS | only for a release | no | no | `ENABLE_LTO` in the steps of the wheels; a release is the run of a tag |
| A deb or rpm package | only for a release | for main and the pull requests | no | `ENABLE_LTO` and `BINDINGS_O1` in the environment of `debian/rules` and of the spec |
| The Linux build of CI | no | no | no | with the coverage: monero-cpp and the module with gcov, monero-project as release |

A release is built as it is shipped: with link-time optimization, which takes the module longer to link, and with `-O3`. The builds of
`main` and of the pull requests leave the first out, and the packages put `-O1` in: they are for checking that the build and the tests
pass, and for a snapshot.

## Cleaning

The tasks `clean:` and `rebuild:` of VS Code run `cmake --build <folder> --target clean`, which removes what CMake knows of the folder
(the objects, the precompiled header and the module) and not what ccache has, so a rebuild is mostly hits. monero-cpp and monero-project
are cleaned by `clean: monero-cpp`, which is for Run Task and not in the menu of the button: it takes the objects of both, and the next
build compiles them again. To start from nothing, remove the folder: `rm -rf build/release`.
