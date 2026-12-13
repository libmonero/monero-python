---
title: Commits and Pull Requests
---
# Commits and Pull Requests

## Commits

A commit message is one line, `<scope>: <what the change does>`, in lowercase and without a period:

```
wallet: add get_incoming_transfers() and get_outgoing_transfers()
tests: stop mining in test_multisig only when it started it
build: link chrono and atomic with boost thread
```

The scope is the part of the repository that the change is about:

| Scope | For |
| --- | --- |
| `wallet`, `utils`, `bindings` | the library: the bindings of `src/cpp` |
| `pyi` | the stubs of `src/monero` |
| `tests` | the tests (older commits have `unit tests` and `integration tests`) |
| `docs` | the docs, the site, the README |
| `build` | CMake, the packaging, the build requirements |
| `ci` | the workflows of `.github` |
| `release` | the release workflow, `release.yml` |
| `bin` | the scripts of `bin/` |
| `vscode` | the configuration of `.vscode` |
| `version` | the version of `pyproject.toml`, for a release: `version: bump to v0.9.14` |

A commit has one change: a fix and a refactoring are two commits. A message says what the change does, and why when it is not
evident from what it does.

## Pull requests

- To `main`, from a branch of your fork.
- The title is written as a commit; the description says what the change is for, in a few lines.
- One topic for each pull request: two unrelated changes are two pull requests.

## What CI checks

| Workflow | On a pull request that changes | What it does |
| --- | --- | --- |
| CI (`ci.yml`) | anything but the docs, the README and the workflows that it does not run | builds the module on Linux, macOS and Windows and the packages (`build-packages.yml`), and calls the workflows of the tests (`test-unit.yml`, `test-integration.yml`, `test-packages.yml`), which run the unit tests on each and the integration tests on Linux, and `test-coverage.yml`, which merges the coverage |
| Docs (`docs.yml`) | the docs, the stubs, the README, the support matrix, the files that the tables of the docs are read from | checks the code of the examples, builds the site with `--strict` |
| Build Packages (`build-packages.yml`) | what CI runs on (it calls it, once for each format: `deb` or `rpm`) | builds the deb packages of resolute, noble, jammy and trixie, on amd64, arm64 and armhf, and the rpm packages of Fedora 45 and 44 and of Enterprise Linux 10, on amd64 and arm64 |
| Checks (`checks.yml`) | anything | pyright on the tests, the scripts and the stubs, with the rules of `.vscode/settings.json`; codespell on the files of git, the words that are not typos are in `.codespellrc`; actionlint and zizmor when `.github/` changes; lychee on the links when `lychee.toml` or `bin/check_links.sh` change |

The checks are not required by GitHub: a maintainer merges a pull request once they pass. [Continuous Integration](ci.md) has all
the workflows.
