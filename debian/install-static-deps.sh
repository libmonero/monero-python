#!/bin/sh
# Installs static expat and unbound in /usr/local, which the archive does not provide
# that way and monero links to. It needs the network and root, so it is meant for a
# build container or a CI runner. Safe to run again.
#
# What is built is installed in a folder (as DESTDIR) and copied from there to /usr/local. With STATIC_DEPS_DIR the folder is that one,
# which CI keeps with actions/cache between runs: what it has is copied and not built again. Without it the folder is a temporary one.
set -eu

jobs=${JOBS:-1}

# the objects of both go through ccache when it is there
if command -v ccache > /dev/null 2>&1; then
    export CC="ccache gcc"
fi

# the flags of the hardening, which expat and unbound get from the environment
. "$(dirname "$0")/../bin/hardening_flags.sh"

work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT

# an absolute path: the builds below run in another folder
stage=${STATIC_DEPS_DIR:-$work/stage}
mkdir -p "$stage"
stage=$(cd "$stage" && pwd)

# no ownership: the files of a restored cache belong to the user of the runner, and in /usr/local they are root's
copy_stage() {
    mkdir -p /usr/local
    cp -a --no-preserve=ownership "$stage/usr/local/." /usr/local/
}

if [ -d "$stage/usr/local" ]; then
    copy_stage
fi

cd "$work"

if [ ! -f /usr/local/lib/libexpat.a ]; then
    wget -nv https://github.com/libexpat/libexpat/releases/download/R_2_7_1/expat-2.7.1.tar.bz2
    echo "45c98ae1e9b5127325d25186cf8c511fa814078e9efeae7987a574b482b79b3d  expat-2.7.1.tar.bz2" | sha256sum -c
    tar -xf expat-2.7.1.tar.bz2
    (cd expat-2.7.1 && ./configure --enable-static --disable-shared --with-pic && make -j"$jobs" && make install DESTDIR="$stage")
    copy_stage
fi

if [ ! -f /usr/local/lib/libunbound.a ]; then
    wget -nv https://www.nlnetlabs.nl/downloads/unbound/unbound-1.22.0.tar.gz
    echo "c5dd1bdef5d5685b2cedb749158dd152c52d44f65529a34ac15cd88d4b1b3d43  unbound-1.22.0.tar.gz" | sha256sum -c
    tar -xzf unbound-1.22.0.tar.gz
    # monero only needs libunbound, skip the daemon and the tools
    (cd unbound-1.22.0 && ./configure --with-libexpat=/usr/local --with-ssl=/usr --enable-static --disable-shared --with-pic && make -j"$jobs" lib && make install-lib DESTDIR="$stage")
    copy_stage
fi

ldconfig
