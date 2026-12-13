---
title: Packages
---
# Packages

The deb and rpm packages of a release are built from {{ source("debian") }} and {{ source("rpm") }}, in a container of each release of
Debian, Ubuntu, Fedora and Enterprise Linux, by {{ source(".github/workflows/build-packages.yml") }}. {{ source(".github/workflows/test-packages.yml") }}
installs each one in a clean container of its release and runs the unit tests on it, and {{ source(".github/workflows/release.yml") }}
attaches them to the release. To build one on your machine, see [Debian Package](../getting_started/build_debian.md) and
[RPM Package](../getting_started/build_rpm.md); which file to download is in [Installation](../getting_started/installation.md).

They are packages of the releases of this project, not packages for the repositories of a distribution: the build needs the network, to
make the static expat and unbound and to get scikit-build-core.

## The releases

This table is read from the two workflows, so it is what CI does at this commit.

| Release | Image | Package | Built on | Tested on | Built by a pull request |
| --- | --- | --- | --- | --- | --- |
{% for row in packages.rows -%}
| {{ row.name }} (`{{ row.id }}`) | `{{ row.image }}` | `{{ row.file }}` | {{ row.built }} | {{ row.tested }} | {{ "yes" if row.pull_requests else "no, only main, a release and a manual run" }} |
{% endfor %}

`<arch>` is what `dpkg --print-architecture` prints for a deb package (`amd64`, `arm64`, `armhf`), and what `uname -m` prints for an rpm
one (`x86_64`, `aarch64`). The rpm packages have no 32 bit build, no release of these distributions has one any more (`ExclusiveArch` of
the spec).

## How a package is built

A deb and an rpm package go through the same steps in a container, which the two scripts do and CI does one at a time:

1. The build dependencies: the `Build-Depends` of {{ source("debian/control") }}, or the `BuildRequires` of
   {{ source("rpm/python3-monero.spec") }}. `--only-deps` of the script installs them and stops.
2. expat and unbound as static libraries ({{ source("bin/install_static_deps.sh") }}).
3. monero-project and then monero-cpp ({{ source("bin/build_monero_cpp.sh") }}).
4. The module, with `pip install . --no-build-isolation` and scikit-build-core, which finds what the steps before built. It is
   installed in the folder that the package takes its files from, and the `pybind11` and `bin` folders that pip leaves there are removed.
5. The package.

`--no-deps` of a script skips step 1, which CI runs in a step of its own. CI also runs steps 2 and 3 before, each in a step, so that its
log and its cache show them apart: the build of the package runs them again, finds them done, and only makes what changed, which is nothing.

A package has no debug symbols. `debian/rules` and the spec clear `CFLAGS`, `CXXFLAGS` and the other flags that `dpkg-buildflags` and `rpm`
export: monero and the module set their own ({{ source("bin/hardening_flags.sh") }} and `CMakeLists.txt`), the same on every distribution
and outside of a package.

| | deb | rpm |
| --- | --- | --- |
| Files | {{ source("debian/control") }}, {{ source("debian/rules") }}, `debian/changelog`, `debian/copyright` | {{ source("rpm/python3-monero.spec") }} |
| Script | {{ source("debian/build.sh") }} | {{ source("rpm/build.sh") }} |
| Build tool | `dpkg-buildpackage --build=binary --no-sign`, which runs the steps of `debian/rules` | `rpmbuild -bb --build-in-place`, which runs `%build` and `%install` of the spec |
| Dependencies installed with | `apt-get build-dep` | `dnf builddep` (EPEL and CRB are enabled first on an Enterprise Linux) |
| The version | {{ source("debian/set-version.sh") }} adds an entry to `debian/changelog` with the version of `pyproject.toml` and the release of the system; there is no need to commit it | `--define pkg_version`, which the script reads from `pyproject.toml`; the spec stops without it |
| The module goes to | `/usr/lib/python3/dist-packages` | `python3_sitearch` of the system |
| The package depends on | `python3` and the libraries that `dh_shlibdeps` finds in the module (`${shlibs:Depends}`) | the libraries that `rpmbuild` finds in the module |
| The package is written to | `debian/artifacts` | `rpm/artifacts` |

Both build in place, on the working tree and its submodules, and not on a tarball, which has none of them.

### The version of a package

The version is the one of `pyproject.toml` only, the scripts read it from there. A tag is a release and has that version alone
(`python3-monero_0.9.14-1noble1_amd64.deb`). Any other build is a snapshot, which has `~git<commit>` after it
(`python3-monero_0.9.14~git1a2b3c4-1noble1_amd64.deb`): the tilde sorts it before the release, so a release is always newer than the
snapshots that came before it, and the name says which commit it was built from.

A snapshot compiles the module with `-O1` and without link-time optimization (`BINDINGS_O1=ON` and `ENABLE_LTO=OFF`, see
[Build Options](../getting_started/build_options.md)), which shortens the build and the link, as nobody installs one from a release. A
release compiles it with `-O3` and with it.

## What CI does

CI builds the packages on every run, one group of jobs for the deb and one for the rpm packages, and a job for each release and
architecture of the table, in a container started once, with a step for each part of the build above. What makes each one quicker:

* ccache, saved by `main` and by the manual runs under `ccache-deb-<release>-<arch>` or `ccache-rpm-<release>-<arch>`. A pull request
  only reads it, and a tag does not save: the release builds every job from the cache of `main`.
* expat and unbound, kept in a cache of their own (`static-deps-<release>-<arch>-...`) whose key has the script that builds them and the
  flags of the hardening that it sources.

The last step of a build checks the hardening of the package. The deb package is unpacked and the module checked with
{{ source("bin/check_elf_hardening.sh") }}; the rpm package is installed in a clean container of its image, as a user would, by
{{ source("rpm/check_install.sh") }}, which imports the module and runs the same check. A library that the module needs and the package
does not depend on fails there, and not on the machine of a user. The step comes after the upload of the package, so that a package that
fails can be downloaded and looked at, and the release needs it to succeed.

### The tests

`test-packages.yml` starts when the builds of a format have passed. For each release and architecture of the *Tested on* column it:

1. downloads the package of the build,
2. installs it in a clean container of the release (`apt-get install ./file.deb`, `dnf install ./file.rpm`, with EPEL first on an Enterprise
   Linux), with what the package depends on and nothing else of what it was built with, and imports the module,
3. makes a virtual environment that sees the module of the system, installs `tests/requirements.txt` in it (with the PyYAML of the release,
   and the `coverage` that its Python takes) and runs the unit tests (`pytest -m unit tests`).

There is no coverage: the module of a package is not built with it. The integration tests do not run on a package either.

To look at a failure, download the package of the run (its artifact is named like the file, and is kept for 14 days) and install it in a
container of the release, as the job does:

```bash
docker run --rm -it -v "$PWD:/workspace" -w /workspace ubuntu:24.04 bash
apt-get update && apt-get install -y ./python3-monero_*.deb
python3 -c 'import monero; print(monero.MoneroUtils.get_version())'
```

### armhf

arm64 and armhf are built on the arm runners of GitHub (`ubuntu-24.04-arm`), in a container of the platform `linux/arm/v7` for armhf.
Not every cpu of those runners can run 32 bit arm, and a container of armhf dies there as soon as it starts. The action
{{ source(".github/actions/armhf-support/action.yml") }} tries the container first: if it runs, it is native; if it does not, it registers
QEMU and the job runs with it, which is much slower but does not fail by the runner that it got.

A native container of 32 bit arm on a 64 bit kernel still reports `aarch64`, which `configure` scripts and cmake go by, and `linux32`
makes it report `armv8l`. {{ source("debian/rules") }} runs the steps with it when that is the case, and
{{ source("bin/linux32_if_needed.sh") }} does it for the steps of CI that run the scripts of `bin/` by themselves. Under QEMU `linux32` is
refused, and the container already reports `armv7l`, so the script runs the command as it is.

## Adding a release

A new release of a distribution is a new image in the matrix. For example, Ubuntu 26.10:

1. Build it by hand in its container, as [Debian Package](../getting_started/build_debian.md) or
   [RPM Package](../getting_started/build_rpm.md) say, and see what it needs: a package of `Build-Depends` or of `BuildRequires` that the
   release does not have, or has with another name or a version that monero does not build with. The spec of Fedora 45 has an example: it asks for `openssl3-devel` in place of `openssl-devel`, as monero does not build
   with OpenSSL 4. Put the difference in the packaging files, with a comment that says why.
2. In {{ source(".github/workflows/build-packages.yml") }}: the list of the `release` of its format (the deb one has a list for the pull
   requests and another for the rest), and the maps `PACKAGE_DIR` and `DOCKER_IMAGE`; for an rpm, `DIST` too.
3. In {{ source(".github/workflows/test-packages.yml") }}: the list of the `release` and the `DOCKER_IMAGE` of its job, and `DIST` for an
   rpm.
4. In the docs: its row in {{ source("docs/mkdocs/packages.yml") }} (the name that the table above shows), its row in the table of
   [Installation](../getting_started/installation.md), the releases of {{ source("README.md") }} (the list of the installation, and the
   images of the build sections), {{ source(".github/release-notes.md") }} and the list of the jobs of
   [Tests](../tests/index.md#in-ci). The Python of the release goes in the comment of the classifiers of
   {{ source("pyproject.toml") }}, if it is a version that has none yet.

The build of the docs fails until the files agree: it reads the two workflows and compares them with `packages.yml` and with those pages,
and it says which one lacks the release. A release that is left out is the same steps the other way round.

A new architecture is a value of `arch` in the matrix, with its runner (`runs-on`), its `PLATFORM` and, for an rpm, its `RPM_ARCH`; the
tests have their own `arch` list. A format that the architecture does not have goes in the `exclude` of the matrix, as the rpm packages
do for armhf.
