#!/bin/sh
# Builds expat and unbound as static libraries and installs them in /usr/local. monero links to both, and what the systems have is not
# what it needs: the packages of Linux only have the shared ones, and the unbound of brew is built with OpenSSL 4 while the module links
# OpenSSL 3 (monero-project does not build with 4, as the build of monero-cpp has it). The versions and the checksums are here and nowhere else.
#
#   install_static_deps.sh [STAGE_DIR]
#
# Used by the Linux build of CI (build-linux.yml), the macOS builds (build-macos.yml), the 32 bit Windows build (build-windows.yml) and the
# deb and rpm packages (debian/rules and rpm/python3-monero.spec), so it is plain sh. It needs the network and the toolchain, and root for the
# copy into /usr/local (sudo is used when it is not root). On Linux it needs the packages of install_dependencies_linux.sh, or the
# Build-Depends of debian/control and the BuildRequires of the spec. On macOS it needs the formulae expat and openssl@3 of brew, which unbound
# is built against, and it does not build expat. On Windows it runs in the MINGW32 shell of MSYS2 and builds unbound only, against the OpenSSL
# and the expat of the shell, and installs it in its prefix (/mingw32), with no sudo: the unbound that MSYS2 has for 32 bit is the 1.17.0 of
# its archive, with which the first lookup of the DNS of the tests ended the process.
#
# What is built is installed in STAGE_DIR (as DESTDIR, no root needed) and copied from there to /usr/local. The folder is the argument or
# STATIC_DEPS_DIR, and CI keeps it with actions/cache: what it has is copied and not built again, so a run with the folder restored only
# copies it. Without one the files are staged in a temporary folder, which is what a build on a machine of your own wants.
#
#   JOBS  the parallel jobs of the builds, the cpus by default
#
# On Linux both libraries get the flags of the hardening of bin/hardening_flags.sh, the same ones that monero and the module are built with,
# and go through ccache when it is there. unbound has no LTO, which its configure turns on when CFLAGS is empty: it makes the links of
# what takes the library in slow.
set -eu

# unbound 1.26.3 has the checksum that NLnetLabs publishes (unbound-1.26.3.tar.gz.sha256), and the signature of expat 2.11.0 was checked with
# the key of its maintainer (3176 EF7D B236 7F1F CA4F  306B 1F9B 0E90 9AF3 7285). Dependabot does not see these two: look at their releases
expat_version=2.11.0
expat_sha256=e4fad0deffe151dbb4ba23226211a4c607765bebfbe02772db3644a928482777
unbound_version=1.26.3
unbound_sha256=9a5d920d9bfbfda561a9e14fad286f3d76906d037c5a152c75c895539da5df04

os=$(uname -s)
# the prefix that the libraries are installed in, and the one of MSYS2 on Windows
prefix=/usr/local
case "$os" in
    MINGW* | MSYS*)
        os=Windows
        prefix=${MINGW_PREFIX:?run it in a MINGW shell of MSYS2}
        ;;
esac

# a 32 bit container on a 64 bit arm kernel still reports aarch64, and configure goes by that: linux32 makes it report armv8l. debian/rules
# does the same for the rest of the build, and CI runs this script in a step of its own, before it
if [ "$os" = Linux ] && [ "$(uname -m)" = aarch64 ] && [ "$(getconf LONG_BIT)" = 32 ]; then
    exec linux32 "$0" "$@"
fi

# an absolute path: the builds run in another folder
root=$(cd "$(dirname "$0")/.." && pwd)

if [ "$os" = Darwin ]; then
    default_jobs=$(sysctl -n hw.ncpu 2> /dev/null || echo 1)
else
    default_jobs=$(nproc 2> /dev/null || echo 1)
fi
jobs=${JOBS:-$default_jobs}

# no sudo on Windows: the prefix of MSYS2 belongs to the user
sudo=
if [ "$os" != Windows ] && [ "$(id -u)" -ne 0 ]; then
    sudo=sudo
fi

if [ "$os" = Linux ] || [ "$os" = Windows ]; then
    # the objects of both go through ccache when it is there
    if command -v ccache > /dev/null 2>&1; then
        export CC="ccache gcc"
    fi
fi
if [ "$os" = Linux ]; then
    # the flags of the hardening, which expat and unbound get from the environment (it does nothing on macOS)
    # shellcheck source=bin/hardening_flags.sh
    . "$root/bin/hardening_flags.sh"
fi

# the headers and the library of brew's unbound would be found before the ones of /usr/local
if [ "$os" = Darwin ] && brew list --versions unbound > /dev/null 2>&1; then
    brew unlink unbound
fi

work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT

stage=${1:-${STATIC_DEPS_DIR:-$work/stage}}
mkdir -p "$stage"
stage=$(cd "$stage" && pwd)

# no ownership: the files of a restored cache belong to the user of the runner, and in /usr/local they are root's
copy_stage() {
    $sudo mkdir -p "$prefix"
    if [ "$os" = Darwin ]; then
        $sudo cp -R "$stage$prefix/." "$prefix/"
    else
        $sudo cp -a --no-preserve=ownership "$stage$prefix/." "$prefix/"
    fi
}

# fetch URL FILE SHA256
fetch() {
    if [ "$os" = Darwin ]; then
        curl --retry 5 --retry-delay 5 -fsSLo "$2" "$1"
        echo "$3  $2" | shasum -a 256 -c -
    else
        wget -nv -O "$2" "$1"
        echo "$3  $2" | sha256sum -c
    fi
}

build_expat() {
    file=expat-${expat_version}.tar.bz2
    fetch "https://github.com/libexpat/libexpat/releases/download/R_$(echo "$expat_version" | tr . _)/$file" "$file" "$expat_sha256"
    tar -xf "$file"
    (
        cd "expat-${expat_version}"
        ./configure --enable-static --disable-shared --with-pic
        make -j"$jobs"
        make install DESTDIR="$stage"
    )
}

build_unbound() {
    file=unbound-${unbound_version}.tar.gz
    fetch "https://www.nlnetlabs.nl/downloads/unbound/$file" "$file" "$unbound_sha256"
    tar -xzf "$file"
    (
        cd "unbound-${unbound_version}"
        if [ "$os" = Darwin ]; then
            # the library only, with no libevent and no DoH, so the module needs neither libevent nor nghttp2
            ./configure --with-libexpat="$(brew --prefix expat)" --with-ssl="$(brew --prefix openssl@3)" --with-libunbound-only --with-libevent=no \
                --enable-static --disable-shared --disable-flto --with-pic
            make -j"$jobs"
            make install DESTDIR="$stage"
        elif [ "$os" = Windows ]; then
            # the OpenSSL and the expat of MSYS2, in its prefix. No --with-pic: the code of Windows is not position independent
            ./configure --prefix="$prefix" --with-libexpat="$prefix" --with-ssl="$prefix" --with-libunbound-only --with-libevent=no \
                --enable-static --disable-shared --disable-flto
            make -j"$jobs" lib
            make install-lib DESTDIR="$stage"
        else
            ./configure --with-libexpat=/usr/local --with-ssl=/usr --enable-static --disable-shared --disable-flto --with-pic
            # monero only needs libunbound, skip the daemon and the tools
            make -j"$jobs" lib
            make install-lib DESTDIR="$stage"
        fi
    )
}

if [ -d "$stage$prefix" ]; then
    copy_stage
fi

cd "$work"

# unbound is built against the expat of /usr/local, so the stage is copied after each library and not once at the end. Only Linux builds
# expat: macOS and Windows have it from brew and from MSYS2
if [ "$os" = Linux ]; then
    if [ -f "$stage$prefix/lib/libexpat.a" ]; then
        echo "expat ${expat_version} is in ${stage}: not built again"
    else
        build_expat
        copy_stage
    fi
fi

if [ -f "$stage$prefix/lib/libunbound.a" ]; then
    echo "unbound ${unbound_version} is in ${stage}: not built again"
else
    build_unbound
    copy_stage
fi
