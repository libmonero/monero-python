#!/bin/sh
# Builds the rpm package of the module, with rpm/python3-monero.spec, in a container of Fedora or of an Enterprise Linux: it installs the
# BuildRequires of the spec and runs rpmbuild in place, on the working tree and its submodules. It needs the network and root, like
# bin/install_static_deps.sh, so it is meant for a build container or a CI runner.
#
# The version is the one declared in pyproject.toml, so it is not repeated here or in the spec. A snapshot, such as the commit that is built,
# comes after it with a tilde, which sorts it before the release: the package is named like python3-monero-0.9.14~git1a2b3c4-1.fc45.x86_64.rpm,
# and python3-monero-0.9.14-1.fc45.x86_64.rpm for a release. The same as debian/set-version.sh does for the deb packages.
#
# usage: rpm/build.sh [--only-deps | --no-deps] [snapshot]    the package is written to rpm/artifacts
#   --only-deps  install the build requirements and stop
#   --no-deps    build with the requirements already installed: CI installs them in a step of its own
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

version=$(sed -n 's/^version = "\(.*\)"$/\1/p' pyproject.toml | head -n 1)
if [ -z "$version" ]; then
    echo "ERROR: could not read the version from pyproject.toml" >&2
    exit 1
fi
snapshot=${1:-}
pkg_version=${version}${snapshot:+~$snapshot}

topdir=$(mktemp -d)
trap 'rm -rf "$topdir"' EXIT
set -- --define "pkg_version $pkg_version" --define "_topdir $topdir"
if [ -n "${JOBS:-}" ]; then
    set -- "$@" --define "_smp_ncpus_max $JOBS"
fi

if [ "$deps" = yes ]; then
    # an Enterprise Linux has some of the BuildRequires in CRB and in EPEL, which its image does not enable
    # shellcheck source=/dev/null
    . /etc/os-release
    case " ${ID_LIKE:-} " in
        *" rhel "*)
            bin/retry.sh dnf -y install epel-release 'dnf-command(config-manager)'
            dnf config-manager --set-enabled crb
            ;;
        *) ;;
    esac

    # the BuildRequires of the spec, with the version defined as the build defines it
    # bin/retry.sh: dnf does not try again when a name does not resolve
    bin/retry.sh dnf -y --setopt=install_weak_deps=False install rpm-build 'dnf-command(builddep)'
    bin/retry.sh dnf -y --setopt=install_weak_deps=False builddep "$@" rpm/python3-monero.spec
fi

if [ "$build" = yes ]; then
    # the workspace of a runner belongs to another user than root, and git refuses a repository of another user. The environment is only for
    # this process, git config would change the one of whoever runs the script
    export GIT_CONFIG_COUNT=1 GIT_CONFIG_KEY_0=safe.directory GIT_CONFIG_VALUE_0='*'

    # in place: the tree that is built is this one, with the submodules that a tarball of git does not have
    rpmbuild -bb --build-in-place "$@" rpm/python3-monero.spec

    mkdir -p rpm/artifacts
    cp "$topdir"/RPMS/*/python3-monero-*.rpm rpm/artifacts/
    ls -l rpm/artifacts
fi
