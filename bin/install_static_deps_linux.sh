#!/usr/bin/env bash
# Builds expat and unbound as static libraries and installs them in /usr/local, for the Linux build of CI (build-linux.yml): monero links
# to both, and the packages of Ubuntu only have the shared ones. Needs the packages of install_dependencies_linux.sh, and root for the
# copy into /usr/local (sudo when it is not root).
#
#   install_static_deps_linux.sh [STAGE_DIR]
#
# What is built is installed in STAGE_DIR (as DESTDIR, no root needed) and copied from there to /usr/local. A folder that CI keeps with
# actions/cache makes the build of the next runs a copy: when STAGE_DIR already has both libraries, nothing is built. Without it the
# files are staged in a temporary folder, which is what a build on a machine of your own wants.
set -euo pipefail

expat_version=2.7.1
expat_sha256=45c98ae1e9b5127325d25186cf8c511fa814078e9efeae7987a574b482b79b3d
unbound_version=1.22.0
unbound_sha256=c5dd1bdef5d5685b2cedb749158dd152c52d44f65529a34ac15cd88d4b1b3d43

sudo=
if [ "$(id -u)" -ne 0 ]; then
    sudo=sudo
fi

work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT

if [ -n "${1:-}" ]; then
    mkdir -p "$1"
    stage=$(cd "$1" && pwd)
else
    stage=$work/stage
    mkdir -p "$stage"
fi

# what the build of unbound needs of expat is in /usr/local, so the stage is copied after each library and not once at the end
install_stage() {
    $sudo mkdir -p /usr/local
    $sudo cp -a --no-preserve=ownership "$stage/usr/local/." /usr/local/
}

if [ -f "$stage/usr/local/lib/libexpat.a" ] && [ -f "$stage/usr/local/lib/libunbound.a" ]; then
    echo "expat ${expat_version} and unbound ${unbound_version} are in ${stage}: not built again"
    install_stage
    exit 0
fi

cd "$work"

wget -nv "https://github.com/libexpat/libexpat/releases/download/R_${expat_version//./_}/expat-${expat_version}.tar.bz2"
echo "${expat_sha256}  expat-${expat_version}.tar.bz2" | sha256sum -c
tar -xf "expat-${expat_version}.tar.bz2"
(
    cd "expat-${expat_version}"
    ./configure --enable-static --disable-shared --with-pic
    make -j"$(nproc)"
    make install DESTDIR="$stage"
)
install_stage

wget -nv "https://www.nlnetlabs.nl/downloads/unbound/unbound-${unbound_version}.tar.gz"
echo "${unbound_sha256}  unbound-${unbound_version}.tar.gz" | sha256sum -c
tar -xzf "unbound-${unbound_version}.tar.gz"
(
    cd "unbound-${unbound_version}"
    # no LTO, which configure turns on when CFLAGS is empty: it makes the links of what takes the library in slow
    ./configure --with-libexpat=/usr/local --with-ssl=/usr --enable-static --disable-shared --disable-flto --with-pic
    # monero only needs libunbound, skip the daemon and the tools
    make -j"$(nproc)" lib
    make install-lib DESTDIR="$stage"
)
install_stage
