---
title: Supported Platforms
---
# Supported Platforms

The systems and the architectures that a release has a file for, and what CI tests on each. On anything else, [build it from
source](dependencies.md). The names of the files, and the Python of each system, are in [Installation](installation.md).

{% set deb = packages.rows | selectattr("format", "equalto", "deb") | list -%}
{% set rpm = packages.rows | selectattr("format", "equalto", "rpm") | list -%}

| Platform | Architectures | File | Python | Tested in CI |
| --- | --- | --- | --- | --- |
| {{ deb | map(attribute="name") | join(", ") }} | {{ deb[0].built }} | a deb package | the Python 3 of the release | the unit tests on the package ({{ deb[0].tested }}), and the ones of the Linux build too. `{{ deb[0].untested }}` is built and its hardening checked, but it is not installed in a test |
| {{ rpm | map(attribute="name") | join(", ") }} | x86_64, aarch64 | an rpm package | the Python 3 of the release | the unit tests on the package, on both |
| macOS {{ platforms.macos }} | arm64 (Apple silicon) | a wheel | {{ platforms.python_macos }} | the unit tests on the wheel, on each version of macOS |
| Windows | 64 bit (x86_64) | a wheel | {{ platforms.python_windows }} | the unit tests on the wheel |
| Windows | 32 bit (x86) | a wheel | {{ platforms.python_windows }}, 32 bit | the unit tests on the wheel |

The integration tests, which need the network of docker of `tests/`, run on Linux x86_64 and arm64 only: there are none on Windows, on macOS
or on 32 bit arm (the docker images of the network have no 32 bit arm). [Tests](../tests/index.md#in-ci) has every job.

The module needs Python {{ platforms.requires_python }} or later. A deb or an rpm package is for the Python 3 of its release and no other,
and a wheel is for one version of Python, the one in its name: for another, build the module from source.

## What there is no file for

* **Macs with an Intel processor.** There is no wheel since 0.9.14: Homebrew makes no bottles for them any more, and GitHub retires its
  Intel runners in 2027.
* **Windows on ARM.** There is no build for it.
* **Linux with `pip`.** There are no wheels for Linux, install the deb or the rpm package of the release, or build from source. A
  package is installed for the Python of the system: a virtual environment has to be made with `--system-site-packages` to see it.
* **Other distributions**, Arch, Alpine, openSUSE and the releases of Debian, Ubuntu and Fedora that are not in the table. Build it from
  source. [Packages](../contributing/packages.md) says how a release is added.
* **32 bit rpm packages.** No release of Fedora or of an Enterprise Linux has a 32 bit one any more.
* **MicroPython, and boards that run no Linux**, such as a Raspberry Pi Pico. The module is an extension of CPython, built on
  monero-project, and they run neither.

## Raspberry Pi

A Raspberry Pi that runs Raspberry Pi OS, which is Debian, or Ubuntu, takes the deb package of its Debian or Ubuntu release. No
Raspberry Pi is in CI: the packages are built for `arm64` and `armhf` and tested on the arm runners of GitHub, not on a Pi.

| System of the Pi | `dpkg --print-architecture` | Package | Pi that can run it |
| --- | --- | --- | --- |
| 64 bit | `arm64` | `python3-monero_<version>-1<release>1_arm64.deb` | the ones with a 64 bit cpu: Pi 3 and later, Zero 2 W. The module is built for ARMv8-A |
| 32 bit | `armhf` | `python3-monero_<version>-1<release>1_armhf.deb` | Pi 2 and later. The module is built for ARMv7-A with the FPU, so the Pi 1 and the Pi Zero, whose cpu is ARMv6, can not run it |

`<release>` is the one of the Debian or Ubuntu that the system is made of: `cat /etc/debian_version` says it for Raspberry Pi OS (`12` is
`bookworm`, `13` is `trixie`), and `lsb_release -cs` for Ubuntu. Install it as any deb package, with `apt` and not with `dpkg`, and check it:

```bash
sudo apt install ./python3-monero_0.9.14-1bookworm1_arm64.deb
python3 -c "import monero; print(monero.MoneroUtils.get_version())"
```

Do not build the module on the Pi. A compiler of monero-project takes up to 1.5 GB of memory and the module more than 2 GB (the table of
[Build Troubleshooting](build_troubleshooting.md#the-compiler-is-killed)), more than most Pi have. Use the package, or build one on a
machine with more memory ([Debian Package](build_debian.md)).

A Pi can be the offline machine of a cold wallet, which signs what a wallet with the network built: see
[Signing Offline with a Cold Wallet](../examples/scenarios/cold_signing.md).
