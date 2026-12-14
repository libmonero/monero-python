---
title: Tests
---
# Tests

The tests are written with [pytest](https://docs.pytest.org/en/stable/) and are in [tests/](https://github.com/libmonero/monero-python/tree/main/tests).
They test the module as a user of the library does: they import `monero`, the module that CMake builds, and call it. There are
about 1200 of them, on the models, the utilities, the daemon and the three wallet types.

| Page | What it has |
| --- | --- |
| [Test Environment](environment/index.md) | the regtest network in docker that the integration tests run on, and the configuration of the tests |
| [Running the Tests](running/index.md) | the commands: setting up, choosing the tests, reading the results, the logs, debugging, the coverage, the thread sanitizer |
| [Test Files](files/index.md) | what each file of `tests/` tests |
| [Writing Tests](writing/index.md) | how a test is made: the base classes, the wallet tests, the markers, the helpers |
| [VS Code](vscode/index.md) | the tasks, the Testing panel, debugging in Python and in C++ |
| [Coverage](../coverage.md) | the coverage reports of the last run of `main` |

## In short

```bash
./bin/setup_venv.sh && . .venv/bin/activate     # the tools of the tests, at the versions of CI
export PYTHONPATH="$PWD/build/release"          # the module that CMake built
pytest -m unit                                  # the unit tests, no server needed
./bin/setup_test_environment.sh                 # the network in docker
pytest -m integration                           # the integration tests
./bin/cleanup_test_environment.sh               # the network down, and what the tests left
```

## Unit and integration tests

Every test has one of two markers, and the two together are the whole suite:

| Marker | What the tests need | How long they take |
| --- | --- | --- |
| `unit` | nothing: the models, the utilities, the calls of the interfaces, an offline full wallet, a keys-only wallet, local fake servers | about half a minute |
| `integration` | a regtest network: two `monerod` nodes and three `monero-wallet-rpc` servers, which `tests/docker-compose.yml` starts | about 45 minutes in CI |

Two more markers are for the tests of the wallet types that do not do something, as [Writing Tests](writing/wallet.md#when-a-wallet-type-does-not-do-something)
explains:

| Marker | Meaning | Passes when |
| --- | --- | --- |
| `not_supported` | the wallet type can not do it | the test raises a "not supported" error |
| `not_implemented` | the wallet type does not do it yet | it is a strict xfail: it xfails while the test fails, and fails once it passes, so that the marker is removed |

## Layout

| Folder | What it tests |
| --- | --- |
| `tests/common` | what is not about a wallet or a daemon: the rpc connection, the errors, `MoneroUtils` (in `monero_utils/`) |
| `tests/daemon/rpc` | the rpc daemon, a file for each topic |
| `tests/daemon/model` | the models of the daemon |
| `tests/wallet` | the wallets, a file for each topic, with a class for each wallet type |
| `tests/wallet/model` | the models of the wallet |
| `tests/utils` | the helpers of the tests, imported as `utils` |
| `tests/config` | the configuration: the servers, the wallets, the network, the data of some tests |

[Test Files](files/index.md) has every file.

## In CI

The CI of each push and pull request (`.github/workflows/ci.yml`) builds the module, and calls the workflows that run the tests on what it built: `test-unit.yml`, `test-integration.yml`, `test-packages.yml` and `test-coverage.yml`. Each is a group of the run, and its jobs are named `<group> / <job>`:

| Job | Tests |
| --- | --- |
| `unit tests / windows-x86_64`, `unit tests / windows-x86`, `unit tests / macos-15`, `unit tests / macos-26` | the unit tests, on the wheel of the platform (the 32 bit one with a 32 bit Python) |
| `unit tests / linux-x86_64`, `unit tests / linux-arm64` | the unit tests, on the module built with coverage on each architecture, on a runner of it |
| `unit tests / linux-armhf` | the same on the module built for 32 bit arm in a container of Ubuntu 24.04 on an arm runner (qemu where its cpu can not run 32 bit arm), the tests and the coverage in the same container. There are no integration tests for armhf: the docker images of the network have none |
| `unit tests / linux-wheel-cp<version>-x86_64`, `unit tests / linux-wheel-cp<version>-arm64` | the unit tests, on the wheel of Linux of each Python (cp310 to cp314), installed with pip in a clean container of the image of that Python on Debian 12, which has none of the libraries of the module: the wheel brings them. No coverage: it is the wheel that is released |
| `integration tests / linux-x86_64`, `integration tests / linux-arm64` | the integration tests, with the network of `tests/docker-compose.yml` (its images are for both), on the module built with coverage |
| `coverage / report` | merges the coverage of all the Linux jobs (unit and integration, x86_64, arm64 and armhf) into the [reports](../coverage.md) |
| `package tests / deb <release> (amd64)`, `package tests / deb <release> (armhf)` | the unit tests, on the deb package of each release (resolute, noble, jammy, trixie, and bookworm outside of pull requests), installed in a clean container as a user would. They have no coverage: the module of a package is not built with it, and the reports are the ones of the Linux jobs, which do not wait for them |
| `package tests / rpm <release> (amd64)`, `package tests / rpm <release> (arm64)` | the same for the rpm package of each release (fedora45, fedora44, el10), installed in a clean container of its image (with EPEL for el10). No coverage either |

- The summary of each test job lists its xfail tests, and the `not_implemented` ones that pass now.
- The logs of the tests, and of the containers for the integration tests, are artifacts of the run, for 14 days.
- On `main`, the docs are published after the coverage report, with its reports.
