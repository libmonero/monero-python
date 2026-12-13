---
title: Continuous Integration
---
# Continuous Integration

The workflows of CI are in [.github/workflows](https://github.com/libmonero/monero-python/tree/main/.github/workflows). Each one says,
in its comments, what it does and why.

## The workflows

| Workflow | Runs on | What it does |
| --- | --- | --- |
| CI (`ci.yml`) | every push to `main`, the pull requests that change the code | calls the three builds and then the tests; on `main`, publishes the docs |
| Unit tests (`test-unit.yml`) | called by CI, after the builds | the unit tests on each platform (Windows 64 and 32 bit, macOS, Linux x86_64, arm64 and armhf), on what the builds made. A Windows or macOS build that failed skips its tests; the tests of each architecture of Linux download the module of their own, and the one whose build failed stops there, with the others running. Every job uploads its coverage: the Linux ones the lcov files of the C++ and the data of coverage.py, Windows and macOS the data of coverage.py only (their wheels are the released ones, not builds with the coverage of the C++) |
| Integration tests (`test-integration.yml`) | called by CI, after the build of Linux | the integration tests on Linux x86_64 and arm64, with the nodes and wallet servers of `tests/docker-compose.yml` in docker |
| Package tests (`test-packages.yml`) | called by CI, after the packages | the deb packages (amd64, armhf) and the rpm ones (amd64, arm64), installed in a clean container of each release, and the unit tests on them: the coverage does not wait for it |
| Coverage (`test-coverage.yml`) | called by CI, after the unit and the integration tests | merges their coverage into the reports, also when a test failed. The data of the tests of Windows and macOS is mapped to the files of the workspace (`[paths]` in the step of the tests report) and counts in the report of the tests |
| Build Linux, Build macOS, Build Windows | called by CI (macOS and Windows by Release too) | the module of each platform: on Linux with the coverage, and the lint of the bindings; on macOS and Windows, the wheels (Windows has two jobs, 64 bit and 32 bit, `windows-x86_64` and `windows-x86`), without link-time optimization, with it when Release builds them |
| Docs (`docs.yml`) | the pull requests that change the docs, the stubs, the README, or a file that a table of the docs is read from (`bin/`, the workflows, `debian/`, `rpm/`, `CMakeLists.txt`, `pyproject.toml`, the requirements and a few more, see the `paths` of the workflow); called by CI on `main` | checks the code of the examples, builds the site with `--strict`; on `main`, publishes it with the coverage reports |
| Build Packages (`build-packages.yml`) | called by CI (every run) and by Release, once for the deb and once for the rpm packages (the input `format`); or by hand | the deb packages, in a container of each release of Debian and Ubuntu, on amd64, arm64 and armhf, and the rpm packages, in a container of each release of Fedora and of Enterprise Linux, on amd64 and arm64. One container per job, and a step for each part of the build (dependencies, static expat and unbound, the package), the same for both formats; the scripts that do it are `debian/build.sh` and `rpm/build.sh`. The snapshots of `main` and of the pull requests compile the module with `-O1` (`BINDINGS_O1`) and without link-time optimization (`ENABLE_LTO`), a release with `-O3` and with it |
| Checks (`checks.yml`) | every push to `main` and every pull request; every Monday | a job for each check of the files that are not built: pyright (the types of the tests, the scripts and the stubs, in strict mode), codespell (the spelling of the files of git), actionlint and zizmor (the workflows, when a file of `.github` changes) and lychee (`./bin/check_links.sh`: the links to the web of the docs, the stubs and the README, on Mondays, by hand and when a pull request changes `lychee.toml` or `bin/check_links.sh`; a page that moved or went away fails the run) |
| Codacy Coverage Reporter (`codacy.yml`) | the end of each run of CI | sends the coverage of the run to Codacy |
| Cleanup Caches (`cleanup-caches.yml`) | a pull request into `main` that is closed or merged | deletes the caches that the pull request made (see the quota, below) |
| Release (`release.yml`) | a tag `v*` | the draft of a release, with its packages and its wheels, built with link-time optimization ([Releases](releases.md)) |

A pull request that only changes the docs or the README does not run CI: the Docs workflow checks it.

## Dependabot

Dependabot proposes the updates once a week, a week after they are published. Each file of versions has its own pull request:

| What | File | Commit prefix |
| --- | --- | --- |
| the actions of the workflows | `.github/workflows/*.yml`, pinned to a commit | `ci` |
| the tools of the build | `requirements-build.txt` (pybind11 stays at 2.x) | `build` |
| the tools of the tests | `tests/requirements.txt` | `test` |
| the tools of the docs | `docs/mkdocs/requirements.in`, mkdocstrings and its parts in a pull request of their own | `docs` |

Its pull requests run the checks of the files that they change, as any other: an update that breaks the build, the tests or the docs
fails there.

<!-- the notes of the cache of the builds, docs/ci-ccache.md, the one place that has them -->
--8<-- "docs/ci-ccache.md"
