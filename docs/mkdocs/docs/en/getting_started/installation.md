---
title: Installation
---
# Installation

The prebuilt packages of a release, for the system or a Python environment.

--8<-- "README.md:installation"

## Which file

| System | File | Python |
| --- | --- | --- |
| Debian 12 (bookworm) | `python3-monero_<version>-1bookworm1_<arch>.deb` | the Python 3 of the system, 3.11 |
| Debian 13 (trixie) | `python3-monero_<version>-1trixie1_<arch>.deb` | the Python 3 of the system, 3.13 |
| Ubuntu 22.04 (jammy) | `python3-monero_<version>-1jammy1_<arch>.deb` | the Python 3 of the system, 3.10 |
| Ubuntu 24.04 (noble) | `python3-monero_<version>-1noble1_<arch>.deb` | the Python 3 of the system, 3.12 |
| Ubuntu 26.04 (resolute) | `python3-monero_<version>-1resolute1_<arch>.deb` | the Python 3 of the system, 3.14 |
| Fedora 45 | `python3-monero-<version>-1.fc45.<arch>.rpm` | the Python 3 of the system, 3.15 |
| Fedora 44 | `python3-monero-<version>-1.fc44.<arch>.rpm` | the Python 3 of the system, 3.14 |
| RHEL, AlmaLinux, Rocky Linux 10 | `python3-monero-<version>-1.el10.<arch>.rpm` | the Python 3 of the system, 3.12 |
| Linux, any distribution with glibc 2.35 or newer (Ubuntu 22.04, Debian 12, Fedora 36, RHEL 10 and the ones after them) | `monero-<version>-cp<python>-cp<python>-manylinux_2_35_<arch>.whl` | the one of the name: `cp312` is Python 3.12, from 3.10 to 3.14 |
| macOS on Apple silicon | `monero-<version>-cp<python>-cp<python>-macosx_<macos>_arm64.whl` | the one of the name: `cp314` is Python 3.14 |
| Windows, 64 bit | `monero-<version>-cp<python>-cp<python>-win_amd64.whl` | the one of the name: `cp313` is Python 3.13 |
| Windows, 32 bit | `monero-<version>-cp<python>-cp<python>-win32.whl` | the same, for a 32 bit Python (`python -c "import struct; print(struct.calcsize('P') * 8)"` prints 32) |

`<arch>` of a deb package is the one that `dpkg --print-architecture` prints: `amd64`, `arm64` or `armhf`. Of an rpm package and of a wheel
for Linux it is the one that `uname -m` prints: `x86_64` or `aarch64`.

A wheel is built for one version of Python, and `pip` refuses it on any other: *is not a supported wheel on this platform*. Install it with
the Python of its name, in a virtual environment of that Python:

```bash
python3.14 -m venv .venv
. .venv/bin/activate
pip install monero-0.9.14-cp314-cp314-macosx_15_0_arm64.whl
```

The `<macos>` of a wheel is the oldest version of macOS that it runs on: a release has wheels for macOS 15 (`15_0`) and 26 (`26_0`).
The libraries that the module needs are in the wheel, and the deb package depends on the ones of the system, which `apt` installs with
it: install it with `apt install ./<file>`, not with `dpkg -i`. The same for an rpm package, which `dnf install ./<file>` installs with its
libraries, not `rpm -i`; on RHEL, AlmaLinux and Rocky Linux enable [EPEL](https://docs.fedoraproject.org/en-US/epel/) first with
`dnf install epel-release`, which has some of them.

The wheel for Linux is built on Ubuntu 22.04 and has the libraries that the module links (Boost, protobuf, libsodium, OpenSSL and
others) in the folder `monero.libs` next to the module, the ones of that release at the time of the build: a fix of one of them reaches
the wheel with the next release, unlike the packages, which use the ones of the system. `pip` refuses it on a system whose glibc is older
than 2.35 (Debian 11, Ubuntu 20.04, RHEL 9) and on one that has no glibc, such as Alpine.

The Fedora 45 package depends on `openssl3-libs`, the OpenSSL 3 that Fedora keeps next to its OpenSSL 4: monero does not build with
OpenSSL 4. It also has no support for Trezor hardware wallets, as monero checks that the protobuf of the system compiles as C++11, and the
protobuf 6 of Fedora 45 does not.

For a version of Python, a system or an architecture that has no package, such as a Mac with an Intel processor, which has no wheel since
0.9.14, [build it from source](build_linux_macos.md).

## Checking the download

--8<-- "SECURITY.md:provenance"

## Checking the installation

```bash
python3 -c "import monero; print(monero.__file__); print(monero.MoneroUtils.get_version())"
```

prints where the module is and its version.

## The other `monero` package

The package [monero](https://pypi.org/project/monero/){ target="_blank" rel="noopener" } of PyPI is another library, monero-python of
monero-ecosystem, which is imported as `monero` as well. The two can not be installed in the same environment: `pip install monero`
installs that one, not this.
