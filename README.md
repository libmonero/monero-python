# Monero Python Library

[![CI](https://github.com/libmonero/monero-python/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/libmonero/monero-python/actions/workflows/ci.yml)
[![Codacy Badge](https://app.codacy.com/project/badge/Grade/f6129b0bbe314061b34a262a4cb89109)](https://app.codacy.com/gh/libmonero/monero-python/dashboard?utm_source=gh&utm_medium=referral&utm_content=&utm_campaign=Badge_grade)
[![Codacy Badge](https://app.codacy.com/project/badge/Coverage/f6129b0bbe314061b34a262a4cb89109)](https://app.codacy.com/gh/libmonero/monero-python/dashboard?utm_source=gh&utm_medium=referral&utm_content=&utm_campaign=Badge_coverage)
[![License](https://img.shields.io/badge/license-MIT-green?logo=data:image/svg%2Bxml;base64,PHN2ZyBmaWxsPSIjZmZmIiB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHdpZHRoPSIxNiIgaGVpZ2h0PSIxNiIgdmlld0JveD0iMCAwIDE2IDE2Ij48cGF0aCBkPSJNOC43NS43NVYyaC45ODVjLjMwNCAwIC42MDMuMDguODY3LjIzMWwxLjI5LjczNmMuMDM4LjAyMi4wOC4wMzMuMTI0LjAzM2gyLjIzNGEuNzUuNzUgMCAwIDEgMCAxLjVoLS40MjdsMi4xMTEgNC42OTJhLjc1Ljc1IDAgMCAxLS4xNTQuODM4bC0uNTMtLjUzLjUyOS41MzEtLjAwMS4wMDItLjAwMi4wMDItLjAwNi4wMDYtLjAwNi4wMDUtLjAxLjAxLS4wNDUuMDRjLS4yMS4xNzYtLjQ0MS4zMjctLjY4Ni40NUMxNC41NTYgMTAuNzggMTMuODggMTEgMTMgMTFhNC40OTggNC40OTggMCAwIDEtMi4wMjMtLjQ1NCAzLjU0NCAzLjU0NCAwIDAgMS0uNjg2LS40NWwtLjA0NS0uMDQtLjAxNi0uMDE1LS4wMDYtLjAwNi0uMDA0LS4wMDR2LS4wMDFhLjc1Ljc1IDAgMCAxLS4xNTQtLjgzOEwxMi4xNzggNC41aC0uMTYyYy0uMzA1IDAtLjYwNC0uMDc5LS44NjgtLjIzMWwtMS4yOS0uNzM2YS4yNDUuMjQ1IDAgMCAwLS4xMjQtLjAzM0g4Ljc1VjEzaDIuNWEuNzUuNzUgMCAwIDEgMCAxLjVoLTYuNWEuNzUuNzUgMCAwIDEgMC0xLjVoMi41VjMuNWgtLjk4NGEuMjQ1LjI0NSAwIDAgMC0uMTI0LjAzM2wtMS4yODkuNzM3Yy0uMjY1LjE1LS41NjQuMjMtLjg2OS4yM2gtLjE2MmwyLjExMiA0LjY5MmEuNzUuNzUgMCAwIDEtLjE1NC44MzhsLS41My0uNTMuNTI5LjUzMS0uMDAxLjAwMi0uMDAyLjAwMi0uMDA2LjAwNi0uMDE2LjAxNS0uMDQ1LjA0Yy0uMjEuMTc2LS40NDEuMzI3LS42ODYuNDVDNC41NTYgMTAuNzggMy44OCAxMSAzIDExYTQuNDk4IDQuNDk4IDAgMCAxLTIuMDIzLS40NTQgMy41NDQgMy41NDQgMCAwIDEtLjY4Ni0uNDVsLS4wNDUtLjA0LS4wMTYtLjAxNS0uMDA2LS4wMDYtLjAwNC0uMDA0di0uMDAxYS43NS43NSAwIDAgMS0uMTU0LS44MzhMMi4xNzggNC41SDEuNzVhLjc1Ljc1IDAgMCAxIDAtMS41aDIuMjM0YS4yNDkuMjQ5IDAgMCAwIC4xMjUtLjAzM2wxLjI4OC0uNzM3Yy4yNjUtLjE1LjU2NC0uMjMuODY5LS4yM2guOTg0Vi43NWEuNzUuNzUgMCAwIDEgMS41IDBabTIuOTQ1IDguNDc3Yy4yODUuMTM1LjcxOC4yNzMgMS4zMDUuMjczczEuMDItLjEzOCAxLjMwNS0uMjczTDEzIDYuMzI3Wm0tMTAgMGMuMjg1LjEzNS43MTguMjczIDEuMzA1LjI3M3MxLjAyLS4xMzggMS4zMDUtLjI3M0wzIDYuMzI3WiIvPjwvc3ZnPg%3D%3D)](https://github.com/libmonero/monero-python/blob/main/LICENSE)

[![Pybind](https://img.shields.io/badge/pybind-v2-blue?logo=python&logoColor=white)](https://github.com/pybind/pybind11)
[![Python](https://img.shields.io/badge/python-3.10_%7C_3.11_%7C_3.12_%7C_3.13_%7C_3.14-blue?logo=python&logoColor=white)](https://github.com/libmonero/monero-python#monero-python-library)
[![Docs](https://img.shields.io/badge/docs-stable-blue?logo=readthedocs)](https://libmonero.github.io/monero-python/)
[![Matrix](https://img.shields.io/badge/matrix-monero--python-blue?logo=matrix)](https://matrix.to/#/#monero-python:monero.social)

A Python library for creating Monero applications using RPC and Python bindings to [monero v0.18.5.3 'Fluorine Fermi'](https://github.com/monero-project/monero/tree/v0.18.5.3).

* Supports wallet and daemon RPC clients.
* Supports client-side wallets using Python bindings.
* Supports a keys-only wallet, which has the keys, the seed and the addresses of an account and needs no daemon.
* Supports multisig, view-only, and offline wallets.
* Wallet types are interchangeable by conforming to a [common interface](https://libmonero.github.io/monero-python/api/wallet/).
* Uses a clearly defined [data model and API specification](https://github.com/libmonero/monero-python/blob/main/docs/monero-spec.pdf) intended to be intuitive and robust.
* Query wallet transactions, transfers, and outputs by their properties.
* Fetch and process binary data from the daemon (e.g. raw blocks).
* Receive notifications when blocks are added to the chain or when wallets sync, send, or receive.

## Architecture

<p align="center">
	<img width="85%" height="auto" src="docs/architecture.png" alt="The architecture of monero-python: a Python application uses the wallets, the daemon client, the utilities and the RPC connection of the library, which are Python bindings of the same classes of monero-cpp, which talks to monero-wallet-rpc and monerod over HTTP(S) and runs wallet2 of monero-project in the process"/><br>
	<i>Build Python applications using RPC or Python bindings to <a href="https://github.com/monero-project/monero">monero-project/monero</a>.  Wallet implementations are interchangeable by conforming to a common interface, <a href="https://libmonero.github.io/monero-python/api/wallet/">MoneroWallet</a>.</i>
</p>


## Sample code

<!-- --8<-- [start:sample-code] -->
```python
from monero import *

# custom wallet listener implementation
class MyWalletListener(MoneroWalletListener):
    def on_sync_progress(self, height: int, start_height: int, end_height: int, percent_done: float, message: str) -> None:
        pass # feed a progress bar?

    def on_output_received(self, output: MoneroOutputWallet) -> None:
        amount: int | None = output.amount
        tx: MoneroTx | None = output.tx
        assert tx is not None # the wallet gives the output with its transaction
        tx_hash: str | None = tx.hash
        is_confirmed: bool | None = tx.is_confirmed
        is_locked: bool | None = output.is_locked

# connect to daemon
daemon: MoneroDaemon = MoneroDaemonRpc("http://localhost:38081", "superuser", "abctesting123")
height: int = daemon.get_height() # 1523651
txs_in_pool: list[MoneroTx] = daemon.get_tx_pool() # get transactions in the pool

# create wallet from mnemonic phrase using Python bindings to monero-project

wallet_config = MoneroWalletConfig(
    path="sample_wallet_full",
    password="supersecretpassword123",
    network_type=MoneroNetworkType.STAGENET,
    server=MoneroRpcConnection("http://localhost:38081", "superuser", "abctesting123"),
    seed="hefty value scenic...",
    restore_height=573936,
)
wallet_full: MoneroWallet = MoneroWalletFull.create_wallet(wallet_config)

listener: MoneroWalletListener = MyWalletListener()

# synchronize the wallet and receive progress notifications
wallet_full.sync(listener)

# synchronize in the background every 5 seconds
wallet_full.start_syncing(5000)

# receive notifications when funds are received, confirmed, and unlocked
wallet_full.add_listener(listener)

# connect to wallet RPC and open wallet
wallet_rpc: MoneroWallet = MoneroWalletRpc("http://localhost:38083", "rpc_user", "abc123")
wallet_rpc.open_wallet("sample_wallet_rpc", "supersecretpassword123")
primary_address: str = wallet_rpc.get_primary_address() # 555zgduFhmKd2o8rPUz...
balance: int = wallet_rpc.get_balance() # 533648366742
txs: list[MoneroTxWallet] = wallet_rpc.get_txs() # get transactions containing transfers to/from the wallet

# send funds from RPC wallet to full wallet
tx_config = MoneroTxConfig(
    account_index=0,
    address=wallet_full.get_address(1, 0),
    amount=250000000000, # send 0.25 XMR (denominated in atomic units)
    relay=False, # create transaction and relay to the network if true
)

created_tx: MoneroTxWallet = wallet_rpc.create_tx(tx_config)
fee: int | None = created_tx.fee # "Are you sure you want to send... ?"
wallet_rpc.relay_tx(created_tx) # relay the transaction

# save and close wallet
wallet_full.close(True)
```
<!-- --8<-- [end:sample-code] -->

## Documentation

* [Documentation](https://libmonero.github.io/monero-python/): the site of the library, with everything below and more
* [Architecture](https://libmonero.github.io/monero-python/api/architecture/), the [glossary](https://libmonero.github.io/monero-python/api/glossary/), [security](https://libmonero.github.io/monero-python/api/security/) and [troubleshooting](https://libmonero.github.io/monero-python/api/troubleshooting/)
* [API reference](https://libmonero.github.io/monero-python/api/wallet/), and the [support of each wallet](https://libmonero.github.io/monero-python/api/wallet_support/) for each method
* [Examples](https://libmonero.github.io/monero-python/examples/): the basics, and scenarios from start to end (a shop, an escrow, a cold wallet, withdrawals, backups)
* [Data model and API specification](https://github.com/libmonero/monero-python/blob/main/docs/monero-spec.pdf), with visual diagrams
* [Tests](https://libmonero.github.io/monero-python/tests/) and [contributing](https://libmonero.github.io/monero-python/contributing/)

## Installation

<!-- --8<-- [start:installation] -->

Every [release](https://github.com/libmonero/monero-python/releases) has prebuilt packages attached:

* Debian and Ubuntu: `python3-monero_<version>-1<distro>1_<arch>.deb` for `bookworm`, `trixie`, `jammy`, `noble` and `resolute` on `amd64`, `arm64` and `armhf`, installed for the system Python 3:
    ```bash
    sudo apt install ./python3-monero_0.9.14-1noble1_amd64.deb
    ```
* Fedora and Enterprise Linux (RHEL, AlmaLinux, Rocky Linux): `python3-monero-<version>-1.<dist>.<arch>.rpm` for Fedora 45 (`fc45`), Fedora 44 (`fc44`) and Enterprise Linux 10 (`el10`) on `x86_64` and `aarch64`, installed for the system Python 3. On Enterprise Linux enable [EPEL](https://docs.fedoraproject.org/en-US/epel/) first, it has some of the libraries that the module needs:
    ```bash
    sudo dnf install ./python3-monero-0.9.14-1.fc45.x86_64.rpm
    ```
* Linux, macOS and Windows: one wheel per Python version, `monero-<version>-<python>-<platform>.whl`:
    ```bash
    pip3 install monero-0.9.14-cp313-cp313-win_amd64.whl
    ```
  On Linux (`manylinux_2_35_x86_64` and `manylinux_2_35_aarch64`) it has the libraries that the module needs, and runs on any distribution with glibc 2.35 or newer, for Python 3.10 to 3.14. On Windows there is a wheel for 64 bit Python (`win_amd64`) and one for 32 bit Python (`win32`).

On anything else, build it from source.

<!-- --8<-- [end:installation] -->

## Building monero-python from source

### Linux and macOS

<!-- --8<-- [start:build-linux-macos] -->

1. Clone the project repository:
    ```bash
    git clone --recurse-submodules https://github.com/libmonero/monero-python.git
    ```
2. Install the build dependencies, on Ubuntu and Debian with the script that CI uses (the packages of apt for monero-project, monero-cpp and the module, and `python3-venv` for the virtual environment of the tests):
    ```bash
    cd monero-python
    ./bin/install_dependencies_linux.sh
    ```
    On other systems, follow the [instructions](https://github.com/woodser/monero-cpp#using-monero-cpp-in-your-project) of monero-cpp.
3. Build monero-project and the monero-cpp submodule (located at `./external/monero-cpp`): `./bin/build_monero_cpp.sh`. It runs 3 jobs, a compiler of monero takes up to 1.5 GB of memory: set `JOBS` for more or fewer.
4. Build monero-python to `./build/release/`:<br>
    ```bash
    cmake -B build/release
    cmake --build build/release
    ```
5. Or build and install monero-python with pip:
    ```bash
    pip3 install . --break-system-packages
    ```
6. Or run build script: `./bin/build_libmonero_python.sh`

> **VS Code:** the repository has tasks to build, test and lint, launch configurations to debug the tests in Python and in C++, and to build and serve the docs: [VS Code](https://libmonero.github.io/monero-python/tests/vscode/).

> **Faster rebuilds:** if [ccache](https://ccache.dev/) is installed it is used automatically for monero and monero-python (pass `-DUSE_CCACHE=OFF` to cmake to disable it). To use it for monero-cpp as well, build that with `-DCMAKE_C_COMPILER_LAUNCHER=ccache -DCMAKE_CXX_COMPILER_LAUNCHER=ccache`. For a faster local rebuild, pass `-DENABLE_LTO=OFF` to skip link-time optimization; the builds of a release keep it on. To compile the bindings faster, pass `-DUSE_PCH=ON` (CMake 3.16 or newer): the header that most of them include is precompiled, and a source of the module took 26 to 41% less with GCC 13, with 0.9 GB more in the build folder. ccache does not cache the files that use it. To compile the module with `-O1` instead of `-O3`, pass `-DBINDINGS_O1=ON` (Release builds with GCC or clang): with GCC 13 it took 198 s of CPU instead of 262 s, and the code that crosses from python to C++ ran 1 to 18% slower, 3 to 9% in most cases. Off by default: the packages of a release and the wheels keep `-O3`, and only the deb and rpm snapshots that CI builds of `main` and of pull requests have it.

<!-- --8<-- [end:build-linux-macos] -->

### Debian package

<!-- --8<-- [start:build-debian] -->

The package is built from [debian/](https://github.com/libmonero/monero-python/tree/main/debian) with `dpkg-buildpackage`, the way CI does it. It installs the build dependencies and some static libraries system wide, so build it in a container of the release you want it for (`ubuntu:26.04`, `ubuntu:24.04`, `ubuntu:22.04`, `debian:trixie` or `debian:bookworm`).

1. Install [Docker](https://docs.docker.com/engine/install/)
2. Clone the repository
    ```sh
    git clone --recursive https://github.com/libmonero/monero-python.git
    ```
3. Build, replacing `ubuntu:24.04` with the release you want
    ```sh
    docker run --rm -it -v <MONERO_PYTHON_DIR_FULL_PATH>:/monero-python -w /monero-python ubuntu:24.04 debian/build.sh
    ```

    * `MONERO_PYTHON_DIR_FULL_PATH` - full path to `monero-python` directory
    * `debian/build.sh` installs the build dependencies of `debian/control`, adds an entry for the version of `pyproject.toml` to `debian/changelog` (there is no need to commit it) with `debian/set-version.sh`, and runs `dpkg-buildpackage --build=binary --no-sign` on the working tree, with its submodules
    * the build uses all the cpus: add `-e JOBS=2` to `docker run` to use less, each compiler needs 1 to 2 GB of memory

4. The package is placed in `monero-python/debian/artifacts`

<!-- --8<-- [end:build-debian] -->

### RPM package

<!-- --8<-- [start:build-rpm] -->

The package is built from [rpm/](https://github.com/libmonero/monero-python/tree/main/rpm) with `rpmbuild`, the way CI does it. It installs the build dependencies and some static libraries system wide, so build it in a container of the release you want it for (`fedora:45`, `fedora:44` or `almalinux:10`).

1. Install [Docker](https://docs.docker.com/engine/install/)
2. Clone the repository
    ```sh
    git clone --recursive https://github.com/libmonero/monero-python.git
    ```
3. Build, replacing `fedora:45` with the release you want
    ```sh
    docker run --rm -it -v <MONERO_PYTHON_DIR_FULL_PATH>:/monero-python -w /monero-python fedora:45 sh rpm/build.sh
    ```

    * `MONERO_PYTHON_DIR_FULL_PATH` - full path to `monero-python` directory
    * `rpm/build.sh` installs the build requirements of `rpm/python3-monero.spec` and runs `rpmbuild` on the working tree, with its submodules. The version is the one of `pyproject.toml`
    * `--only-deps` installs the requirements and stops, `--no-deps` builds with them installed already: `sh rpm/build.sh --only-deps`, then `sh rpm/build.sh --no-deps`. `debian/build.sh` has the same two
    * the build uses all the cpus: add `-e JOBS=2` to `docker run` to use less, each compiler needs up to 3 GB of memory

4. The package is placed in `monero-python/rpm/artifacts`

<!-- --8<-- [end:build-rpm] -->

### Linux wheel

<!-- --8<-- [start:build-wheel-linux] -->

The wheel of a release is built in a container of Ubuntu 22.04, the way CI does it ([bin/build_wheel.sh](https://github.com/libmonero/monero-python/blob/main/bin/build_wheel.sh)): the libraries that the module links are copied into the wheel, so it runs on any distribution with glibc 2.35 or newer. It is for `x86_64` and `aarch64`, and for one version of Python (3.10 to 3.14), which `uv` downloads: the system Python is not used.

1. Install [Docker](https://docs.docker.com/engine/install/)
2. Clone the repository
    ```sh
    git clone --recursive https://github.com/libmonero/monero-python.git
    ```
3. Build, in one container: the dependencies of the deb package of Ubuntu 22.04, monero-project and monero-cpp, and the wheel for the version of Python that you want
    ```sh
    docker run --rm -it -v <MONERO_PYTHON_DIR_FULL_PATH>:/monero-python -w /monero-python ubuntu:22.04 sh -c '
      sh debian/build.sh --only-deps &&
      DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends python3-venv &&
      bin/install_static_deps.sh &&
      bin/build_monero_cpp.sh &&
      bin/build_wheel.sh 3.12'
    ```

    * `MONERO_PYTHON_DIR_FULL_PATH` - full path to `monero-python` directory
    * for more versions of Python, add a `bin/build_wheel.sh <version>` at the end of the command for each: monero-project and monero-cpp are built once
    * `ENABLE_LTO=OFF` in the environment of the last command builds the module without link-time optimization, which is shorter: CI does it for everything but a release
    * `-e JOBS=2` in `docker run` sets the parallel jobs: without it monero-project and monero-cpp use 3 and the wheel all the cpus, and each compiler needs 1 to 3 GB of memory

4. The wheel is placed in `monero-python/wheelhouse`: `pip install` it in an environment of the Python that it was built for

For the machine that you build on, with no container, `./bin/build_wheel.sh` builds the wheel for the Python of the environment (the `.venv` that `bin/setup_venv.sh` makes has the tools) after monero-project and monero-cpp, and repairs it with the tool of the system: auditwheel on Linux, delocate on macOS, delvewheel on Windows (in an MSYS2 shell). Its tag is the one of the glibc of the machine, so it runs on the same ones or newer. It is the **Wheel** entry of the button **Build** of VS Code.

<!-- --8<-- [end:build-wheel-linux] -->

### Windows

<!-- --8<-- [start:build-windows] -->

1. Download and install [MSYS2](https://www.msys2.org/).
2. Press the Windows button and launch `MSYS2 MINGW64`.
3. Update packages: `pacman -Syu` and confirm at prompts.
4. Relaunch MSYS2 (if necessary) and install dependencies:

     ```
     pacman -S mingw-w64-x86_64-toolchain make mingw-w64-x86_64-cmake mingw-w64-x86_64-openssl mingw-w64-x86_64-zeromq mingw-w64-x86_64-libsodium mingw-w64-x86_64-unbound mingw-w64-x86_64-protobuf git gettext base-devel wget
     ```

5. Clone repo: `git clone --recurse-submodules https://github.com/libmonero/monero-python.git`
6. Install the packages at the versions that CI uses (ICU, hidapi and libusb, boost, pybind11, and OpenSSL with the packages that link to it). [bin/msys2_pins.txt](https://github.com/libmonero/monero-python/blob/main/bin/msys2_pins.txt) has them with their sha256, and the script downloads, checks and installs a group of them:

     ```
     cd monero-python
     for group in icu hidapi-libusb boost pybind11 openssl; do bin/install_msys2_pins.sh $group; done
     ```

     hidapi and libusb were removed from the msys2 mingw64 repo, the script installs the archived packages. OpenSSL is at 3.6.5 because the net_ssl.cpp of monero-project does not build with OpenSSL 4, and the packages that link to it go back with it (unbound, ldns, curl, libarchive, hiredis, libssh2 and ngtcp2): the ones of the repo are rebuilt against OpenSSL 4. CI also pins the MinGW toolchain (`bin/install_msys2_pins.sh toolchain`), see [build-windows.yml](https://github.com/libmonero/monero-python/blob/main/.github/workflows/build-windows.yml).

7. Build monero-cpp, located as a submodule at ./external/monero-cpp:

    ```
    cd external/monero-cpp
    ./bin/build_libmonero_cpp.sh
    cd ../..
    ```

8. Build monero-python:

    ```
    cmake -B build/release
    cmake --build build/release
    ```

9. Or run build script: `./bin/build_libmonero_python.sh`

**32 bit:** the steps are for `MSYS2 MINGW64`. CI also builds the module for a 32 bit Python, in `MSYS2 MINGW32`: the mingw32 repo of MSYS2 only has a toolchain left, so [bin/msys2_pins_i686.txt](https://github.com/libmonero/monero-python/blob/main/bin/msys2_pins_i686.txt) pins the libraries from its archive (`bin/install_msys2_pins.sh libs i686`, then `openssl i686`), and monero-project is built with `-D ARCH=i686 -D BUILD_64=OFF` and its `32-bit-toolchain.cmake`. [build-windows.yml](https://github.com/libmonero/monero-python/blob/main/.github/workflows/build-windows.yml) has the steps.

<!-- --8<-- [end:build-windows] -->

## Use RPC servers in your project

1. Download and install [Monero CLI](https://web.getmonero.org/downloads/).
2. Start monerod, e.g.: `./monerod --stagenet` (or use a remote daemon).
3. Start monero-wallet-rpc, e.g.: `./monero-wallet-rpc --daemon-address http://localhost:38081 --stagenet --rpc-bind-port 38083 --rpc-login rpc_user:abc123 --wallet-dir ./`

> [!NOTE]
> On Windows, first install MSYS2:
> 1. Install [MSYS2](https://www.msys2.org/).
> 2. Environment variables > System variables > Path > Edit > New > C:\msys64\mingw64\bin


## Memory Growth

The transactions, transfers and outputs that a wallet or a daemon returns are linked both ways, in cycles that the garbage collector of Python can not see. An application that runs for long frees them with `MoneroUtils.free` once it is done with them: [Memory](https://libmonero.github.io/monero-python/api/architecture/#memory).

If you still see unrestricted memory growth, consider applying [jemalloc](https://jemalloc.net/) to improve memory management with `malloc`. In many cases, this can completely resolve the memory growth.

For example: `export LD_PRELOAD=/path/to/libjemalloc.so.2` then run your app. It has to be the shared library, on Debian and Ubuntu it comes with the `libjemalloc2` package. A static `.a` archive is ignored.

## Running Python tests

1. Set up the environment, with the tools at the versions of CI, and build the module as above:
    ```bash
    ./bin/setup_venv.sh
    . .venv/bin/activate
    export PYTHONPATH="$PWD/build/release"
    ```
2. Run the unit tests, which need no daemon or wallet RPC server:
    ```bash
    pytest -m unit
    ```
3. Start the regtest network of the integration tests in docker (two daemons and three wallet RPC servers), run them, and stop it:
    ```bash
    docker compose -f tests/docker-compose.yml up -d node_1 node_2 xmr_wallet_1 xmr_wallet_2 xmr_wallet_3
    pytest -m integration
    docker compose -f tests/docker-compose.yml down -v
    ```
    To use servers of your own instead, set them in [config.ini](tests/config/config.ini) and `export IN_CONTAINER=false`.

The [Tests](https://libmonero.github.io/monero-python/tests/) pages have the rest: the layout of the tests, how to choose them, their logs, debugging and coverage.

## Related projects

* [monero-cpp](https://github.com/woodser/monero-cpp)
* [monero-c](https://github.com/libmonero/monero-c)
* [monero-java](https://github.com/woodser/monero-java)
* [monero-kotlin](https://github.com/libmonero/monero-kotlin)
* [monero-ts](https://github.com/woodser/monero-ts)
* [monero-csharp](https://github.com/libmonero/monero-csharp)

## License

This project is licensed under MIT.

## Sponsors
We would like to thank our sponsors for their financial contributions that keep this project up and running!

<table>
    <tr>
        <th>
            <img src="docs/sponsors/monero-community.jpg" alt="Monero Community" width="100" height="100"/><br>
            Monero Community
        </th>
        <td>
            The maintenance of this project for a first stable release has been generously funded by the Monero Community Crowdfunding System (see <a href="https://repo.getmonero.org/monero-project/ccs-proposals/-/merge_requests/598">proposal</a>).
        </td>
    </tr>
</table>

## Donations

If this library has been valuable to you, please consider donating to support its continued development. 🙏

<p align="center">
  <code>XMR</code><br>
	<img src="donate.png" alt="QR code of the Monero address for donations" style="margin-top: 5px" width="115" height="115"/><br>
	<code>84rXAu3QhsfbQ2vbxyoEptbRLZ2gtyL8k2qCeJwM5AU4FcxVDEbLRuxMZD5pXD1TR295Nodn7y9mkjoMemHrnMqa9ZnJTza</code>
</p>
