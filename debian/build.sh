#!/bin/sh
# Builds the deb package of the module, from debian/, in a container of Debian or Ubuntu: it installs the Build-Depends of debian/control, adds
# the version of pyproject.toml to debian/changelog (debian/set-version.sh), runs dpkg-buildpackage in place, on the working tree and its
# submodules, and moves the package to debian/artifacts. It needs the network and root, like bin/install_static_deps.sh, so it is meant for a
# build container or a CI runner. The same as rpm/build.sh does for the rpm packages.
#
# usage: debian/build.sh [--only-deps | --no-deps] [snapshot]    the package is written to debian/artifacts
#   --only-deps  install the build dependencies and stop
#   --no-deps    build with the dependencies already installed: CI installs them in a step of its own
#   snapshot     comes after the version with a tilde, as debian/set-version.sh does: python3-monero_0.9.14~git1a2b3c4-1noble1_amd64.deb
#   JOBS         the parallel jobs of the build, the cpus of the container by default
set -eu

cd "$(dirname "$0")/.."

deps=yes
build=yes
case "${1:-}" in
    --only-deps) build=no; shift ;;
    --no-deps) deps=no; shift ;;
    *) ;;
esac
snapshot=${1:-}

if [ "$deps" = yes ]; then
    export DEBIAN_FRONTEND=noninteractive
    # man-db would rebuild its index after each package that has a page of the manual
    echo "man-db man-db/auto-update boolean false" | debconf-set-selections || true
    # apt already tries 3 times, in 7 seconds, and a lookup of the DNS that failed for longer, which CI has had, failed the job: 6 tries wait
    # a minute
    apt-get -o Acquire::Retries=6 update
    apt-get -o Acquire::Retries=6 install -y --no-install-recommends dpkg-dev
    apt-get -o Acquire::Retries=6 build-dep -y --no-install-recommends ./
fi

if [ "$build" = yes ]; then
    # the workspace of a runner belongs to another user than root, and git refuses a repository of another user. The environment is only for
    # this process, git config would change the one of whoever runs the script
    export GIT_CONFIG_COUNT=1 GIT_CONFIG_KEY_0=safe.directory GIT_CONFIG_VALUE_0='*'

    # the distribution of the system, which is the release that the package is for
    debian/set-version.sh "" "$snapshot"
    dpkg-buildpackage --build=binary --no-sign --jobs="${JOBS:-auto}"

    # dpkg-buildpackage writes the package next to the tree
    mkdir -p debian/artifacts
    mv ../python3-monero_*.deb debian/artifacts/
    ls -l debian/artifacts
fi
