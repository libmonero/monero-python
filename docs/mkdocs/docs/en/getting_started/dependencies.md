---
title: Dependencies
---
# Dependencies

What it takes to build the module from source, and what it takes to run it, to test it and to make its docs, with the package that each
system calls it and the file where each version is pinned. The versions are read from the files that pin them when the site is built, so
they are the ones of the commit that the site is of.

## What the build needs

| Dep | Min. version | Built from source | Debian/Ubuntu pkg | Fedora/RHEL pkg | Homebrew | MSYS2 pkg | Optional | Purpose |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
{% for row in deps.table -%}
| {{ row.dep }} | {{ row.min }} | {{ row.built }} | {{ row.debian }} | {{ row.fedora }} | {{ row.homebrew }} | {{ row.msys2 }} | {{ row.optional }} | {{ row.purpose }} |
{% endfor %}

A blank cell is a package that CI does not install on that system: it comes with another package, the system has it, or the module does not
use it there. **Optional** is a library that the module builds without; the other ones the build looks for and links.

[^monero]: The least version that the README of monero-project gives, at the commit that the submodule points to. `?` is a version that it does not give.
[^openssl]: Not 4: `net_ssl.cpp` of monero-project and Boost 1.85 do not build with it. On Fedora 45 and later `openssl3-devel` takes the place of `openssl-devel`, and on macOS the `openssl@4` that Homebrew may have must not be linked.
[^static]: Built as a static library by `bin/install_static_deps.sh`, see [below](#expat-and-unbound): what the systems have is not what monero needs.

The libraries of the table that the module is linked to are Boost, OpenSSL, protobuf, libsodium, hidapi, libusb and unbound: the rest are
what monero-project needs to be built. The module takes monero-project and monero-cpp in as static libraries.

### Linux

On Debian and Ubuntu one script installs the packages of the column, and the ones of the tools:

```bash
./bin/install_dependencies_linux.sh
```

The packages are not pinned: they are the versions of the release of the distribution, which is Ubuntu 24.04 in CI.
`./bin/show_versions_linux.sh` prints the ones that you have installed, and every Linux job of CI prints the same in its log, to compare
them. The script is checked against this table when the site is built: a package that one has and the other has not fails the build.

The deb and rpm packages are built in a clean container of each release, with the `Build-Depends` of `debian/control` and the
`BuildRequires` of `rpm/python3-monero.spec`: [Debian package](build_debian.md) and [RPM package](build_rpm.md). They also install the
tools that build expat and unbound from source (autoconf, libtool, bison, flex, gperf, libevent, nettle and zstd), the pybind11 of the
distribution, and they need the network, for the static libraries and for scikit-build-core, which not every release has.

Boost is looked for by CMake with the components `thread`, `chrono`, `atomic`, `serialization`, `filesystem` and `program_options`, and
`system` before 1.69 and `regex` before 1.84, which are libraries until then.

### macOS

CI builds on Apple silicon only (macOS 15 and 26). The formulae of the column are installed with `brew install`, and Boost 1.85, which
Homebrew has disabled, with `./bin/install_boost_macos.sh`, which takes it from a tap of its own. The compiler is the one of Xcode.

### Windows

The build is made in MSYS2, `MINGW64` for a 64 bit Python and `MINGW32` for a 32 bit one: [Windows](build_windows.md). The packages that
have to be at an exact version are pinned with their sha256 in `bin/msys2_pins.txt`, in groups that
`./bin/install_msys2_pins.sh <group>` downloads, checks and installs. The versions of the repository of MSYS2 change, and some of these
have been taken out of it.

| Group (64 bit) | Packages |
| --- | --- |
{% for group, packages in deps.msys2.items() -%}
| `{{ group }}` | {% for package in packages %}`{{ package }}`{{ ", " if not loop.last else "" }}{% endfor %} |
{% endfor %}

The 32 bit packages of `bin/msys2_pins_i686.txt`, from the archive of MSYS2, which has only a toolchain for it now:

| Group (32 bit) | Packages |
| --- | --- |
{% for group, packages in deps.msys2_i686.items() -%}
| `{{ group }}` | {% for package in packages %}`{{ package }}`{{ ", " if not loop.last else "" }}{% endfor %} |
{% endfor %}

## The Python tools

`pip install -r requirements-build.txt`, or `./bin/setup_venv.sh`, which installs this and the tools of the tests and of the docs in
`.venv`:

| Package | Version | Used |
| --- | --- | --- |
{% for package in deps.build_tools -%}
| `{{ package.name }}` | `{{ package.version }}` | {{ package.where }} |
{% endfor %}

`pyproject.toml` asks for `{{ deps.python.build_system | join("`, `") }}` to build, which is wider than these pins: the pins are what CI
uses, the ranges what builds. pybind11 is at the same version on every platform, so that the signatures that it writes in the module, which
`bin/lint_bindings.py` checks against the stubs of `src/monero`, are the same. CI and the wheels use the one of `requirements-build.txt`,
and the Windows build of the README the package of MSYS2 at the same version; the deb and rpm packages use the one of the distribution.

!!! warning "pybind11 of the system"
    The pybind11 that `apt` installs is not the one of CI and writes other signatures. Build with the one of `requirements-build.txt`:
    `-Dpybind11_DIR="$(python3 -m pybind11 --cmakedir)"`, with the Python of `.venv` first in the path.

## expat and unbound

monero links both as **static** libraries, and the systems do not have what it needs: Linux packages only have the shared ones, and the
unbound of Homebrew is built with OpenSSL 4. `bin/install_static_deps.sh` builds them from source, checks the checksum of the tarball, and
installs them in `/usr/local`:

| Library | Version |
| --- | --- |
| expat | `{{ deps.expat }}` |
| unbound | `{{ deps.unbound }}` |

It is used by the Linux, macOS and 32 bit Windows builds, and by the deb and rpm packages. On Linux both get the hardening flags of
`bin/hardening_flags.sh`, the ones monero and the module are built with. Dependabot does not see these two versions: when one is changed,
the checksum is changed with it, and the release of the library is checked first.

## The code that is built in

| Project | How it is there |
| --- | --- |
| [monero-cpp](https://github.com/woodser/monero-cpp){ target="_blank" rel="noopener" } | the submodule `external/monero-cpp`: the C++ library that the bindings wrap |
| [monero-project](https://github.com/monero-project/monero){ target="_blank" rel="noopener" } | the submodule of monero-cpp, `external/monero-cpp/external/monero-project`, with its own submodules (RandomX, RapidJSON, supercop, trezor-common) |

The version of each is the **commit** that the submodule points to: `git submodule status --recursive` prints it. `./bin/update_submodules.sh`
brings them to the commit that the checkout points to, recursively; a new commit of a submodule is a change of the repository like any other.
Only the targets `wallet` and `cryptonote_protocol` of monero-project are built, which is what the module links.

## To run the module

**Python {{ deps.python.requires }} and nothing else from Python**: the module has no Python dependencies (`dependencies = []` in
`pyproject.toml`). What it needs are native libraries, and where they come from depends on how it is installed:

| Installed as | The native libraries |
| --- | --- |
| a wheel (macOS, Windows) | inside the wheel: `delocate` (macOS) and `delvewheel` (Windows) copy them in when the wheel is made |
| a deb package | the packages of the system, which `apt` installs with it: `${shlibs:Depends}` in `debian/control` is made from what the module is linked to |
| an rpm package | the same, with the requirements that `rpmbuild` finds from what the module is linked to |
| built from source | the ones of the system, found when the module is loaded |

On Linux the module is linked to the shared libraries below, which `./bin/install_dependencies_linux.sh test` installs on Ubuntu 24.04
(the names are the ones of that release, and change with the others):

{% for package in deps.apt_test_libs %}`{{ package }}`{{ ", " if not loop.last else "." }}{% endfor %}

A daemon or a wallet RPC server is not a dependency of the module: it is what the RPC classes talk to, from the
[Monero CLI](https://web.getmonero.org/downloads/){ target="_blank" rel="noopener" } or from the images of the tests. For a process that
runs for long, [jemalloc](https://jemalloc.net/){ target="_blank" rel="noopener" } is an optional help against the growth of the memory, see
[Memory](../api/architecture.md#memory).

## To test the module

Tools of Python, `pip install -r tests/requirements.txt`:

| Package | Version |
| --- | --- |
{% for package in deps.test_tools -%}
| `{{ package.name }}` | `{{ package.version }}` |
{% endfor %}

Besides them:

- **`lcov`** and `libjson-xs-perl`, for the coverage of the C++ (`./bin/capture_coverage.sh`). The second is not a dependency of lcov, and
  without it lcov reads the output of gcov ten times slower.
- **Docker**, for the integration tests: a regtest network of two daemons and three wallet RPC servers, from the images
  {% for image in deps.images %}`{{ image }}`{{ ", " if not loop.last else "." }}{% endfor %} The tag of the Monero images is `MONERO_TAG`,
  `master` by default: it is not pinned. See [the test environment](../tests/environment/index.md).
- **`gdb`**, to debug the C++ of the module from VS Code, and the **ThreadSanitizer** runtime that comes with GCC (`libtsan`), for the
  [thread sanitizer](../tests/running/thread-sanitizer.md).

The unit tests need none of these but Python (and `lcov` for their coverage): no daemon and no wallet.

## To build the docs and run the checks

`./bin/docs.sh` installs the tools of `docs/mkdocs/requirements.in` in `.cache`, again when the file changes. CI makes the site with Python
{{ deps.python.ci_docs }}. The file pins {{ deps.docs_tools | length }} packages, the ones that MkDocs needs with the ones that its plugins
pull in, so that a build does not change with a release of any of them:

??? note "All the packages of the docs"

    | Package | Version |
    | --- | --- |
    {% for package in deps.docs_tools -%}
    | `{{ package.name }}` | `{{ package.version }}` |
    {% endfor %}

The tools of the checks of `.github/workflows/checks.yml` are not in a requirements file:

| Tool | Version | Checks |
| --- | --- | --- |
| codespell | `{{ deps.checks.codespell }}` | the spelling (`./bin/check_spelling.sh`) |
| actionlint | `{{ deps.checks.actionlint }}` | the workflows (`./bin/lint_workflows.sh`) |
| zizmor | `{{ deps.checks.zizmor }}` | the security of the workflows |
| lychee | `{{ deps.checks.lychee }}` | the links of the docs (`./bin/check_links.sh`) |

## In CI

| | |
| --- | --- |
| Runners | `ubuntu-24.04` and `ubuntu-24.04-arm`, `windows-latest`, `macos-15` and `macos-26` |
| Compilers | the GCC of Ubuntu 24.04 (13), the toolchain of MSYS2 on Windows (pinned above), the compiler of Xcode on macOS |
| Python | {{ deps.python.ci }} for Linux and Windows, {{ deps.python.ci_macos }} for macOS (`.github/python-version` and `.github/python-version-macos`), {{ deps.python.ci_docs }} for the docs and the checks |
| Actions | pinned to a commit, with the version in a comment |

Dependabot looks every week at the actions and at the three requirements files, and waits seven days after a release before it proposes
it. The updates of each file come in one pull request, but for the docs, which have one for the tools that have to move together
(mkdocstrings, autorefs, griffe and pymdown-extensions) and one for the rest. See [Continuous Integration](../contributing/ci.md).

## Where each version is pinned

| What | Where it is pinned | Who moves it |
| --- | --- | --- |
| Python tools that build the module | {{ source("requirements-build.txt") }} | Dependabot; pybind11 stays at 2.x |
| Python tools that run the tests | {{ source("tests/requirements.txt") }} | Dependabot |
| Python tools that build the docs | {{ source("docs/mkdocs/requirements.in") }} | Dependabot |
| The actions of the workflows | the workflows, each one at a commit with its version in a comment | Dependabot |
| expat and unbound, as static libraries | {{ source("bin/install_static_deps.sh") }}, with their checksums | by hand: Dependabot does not see them |
| The packages of Windows (MSYS2) | {{ source("bin/msys2_pins.txt") }} and {{ source("bin/msys2_pins_i686.txt") }}, with their checksums | by hand |
| The packages of Linux | {{ source("bin/install_dependencies_linux.sh") }}, {{ source("debian/control") }} and {{ source("rpm/python3-monero.spec") }}: names, **not versions** | the distribution |
| The formulae of macOS | the macOS workflow, and {{ source(".github/python-version-macos") }} for Python | Homebrew |
| monero-cpp and monero-project | the submodules, at a commit | by hand, with `git submodule update` |
| The tools of the checks | the checks workflow and {{ source("bin/check_links.sh") }} | by hand |
| The images of the integration tests | {{ source("tests/docker-compose.yml") }} | by hand |
| The table at the top | {{ source("docs/mkdocs/dependencies.yml") }} | by hand, checked against the files above when the site is built |

## Seeing what you have

Your machine can differ from CI, and a test that fails only on it is often a version:

| To see | Run |
| --- | --- |
| the Python tools against the pins | `./bin/setup_venv.sh` makes `.venv` with the pinned versions; `pip list` in it shows them |
| the packages of apt that the build and the tests use | `./bin/show_versions_linux.sh` |
| the submodules | `git submodule status --recursive` |
| the libraries that a module is linked to | `readelf -d build/release/monero*.so` (Linux), the `NEEDED` lines |

## Changing one

| To change | Do |
| --- | --- |
| a Python tool | edit its requirements file, or merge the pull request of Dependabot. `pybind11` and `pybind11-stubgen` stay where they are: see the comments of the file |
| expat or unbound | change `*_version` and `*_sha256` in `bin/install_static_deps.sh`, after checking the checksum or the signature that the project publishes |
| a package of MSYS2 | put the new file and its sha256 in `bin/msys2_pins.txt`, and its version in the name of the step of its group in `build-windows.yml` |
| a package of apt or of rpm | the list of `bin/install_dependencies_linux.sh`, and `debian/control` and the spec: they have to say the same. Then the table at the top |
| monero-cpp or monero-project | move the submodule to a commit, build, run the tests, and commit the new pointer |
