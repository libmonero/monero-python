#!/usr/bin/env bash
# Builds monero-project and monero-cpp, the static libraries the python module links to.
# CI and the deb package use it on Linux and macOS. Windows has its own toolchain,
# see .github/workflows/build-windows.yml.
#
#   bin/build_monero_cpp.sh [monero-project|monero-cpp]
#
# With no argument it builds both, in that order; with one it builds that project only, for a CI that shows each in a step of its own.
# monero-cpp needs the build of monero-project.
#
#   JOBS      parallel jobs for monero-project and monero-cpp, 3 by default
#   COVERAGE  ON builds monero-cpp with coverage, anything else without it. The build folder is kept between runs, so each run says it:
#             the value of the last one would stay in its cache
#   SANITIZE  thread builds monero-cpp with ThreadSanitizer, in build-tsan-monero-cpp/ of the root, and monero-project with it too (see
#             MONERO_PROJECT_VARIANT): the build of the module with ENABLE_TSAN links those, see "Thread Sanitizer" in the docs
#   MONERO_PROJECT_VARIANT  how monero-project is built, each one in its own folder, build/<variant> of monero-project, so the others stay as
#             they are. The build of the module is told which with -DMONERO_PROJECT_BUILD=. monero-cpp does not depend on it: its static
#             library only reads the sources of monero-project.
#               release  optimized, in build/release: the default, and the one that the module and the packages link
#               debug    optimized and with the symbols (RelWithDebInfo), in build/debug, for the debugger to step into it
#               tsan     as debug and with ThreadSanitizer, in build/tsan: the default with SANITIZE=thread. The first build takes hours
#   OPENSSL_ROOT_DIR  the openssl both projects are built with, they look for brew's otherwise on macOS
set -euo pipefail

# the path of the disk, without the links in it: rpmbuild --build-in-place builds in a link to the working tree, and cmake keeps the path that
# it is run in in its flags, so the build of the package would compile again what the steps before it built under the real path
root=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd -P)
jobs=${JOBS:-3}

case "${SANITIZE:-}" in
    ""|thread) ;;
    *) echo "SANITIZE is thread or empty, not '$SANITIZE'" >&2; exit 1;;
esac

variant=${MONERO_PROJECT_VARIANT:-}
if [ -z "$variant" ]; then
    if [ "${SANITIZE:-}" = thread ]; then variant=tsan; else variant=release; fi
fi
case "$variant" in
    release|debug|tsan) ;;
    *) echo "MONERO_PROJECT_VARIANT is release, debug or tsan, not '$variant'" >&2; exit 1;;
esac

what=${1:-all}
case "$what" in
    all|monero-project|monero-cpp) ;;
    *) echo "usage: $0 [monero-project|monero-cpp]" >&2; exit 2;;
esac

# monero builds with -march=native unless it is told which cpu to build for, and objects compiled
# on a machine with newer instructions, restored by ccache or shipped in a package, end in an illegal
# instruction on another cpu
# On armhf the +fp is needed: -march=armv7-a alone drops the FPU that the gcc of Debian and Ubuntu
# defaults to (-march=armv7-a+fp, hard float), and it fails with "-mfloat-abi=hard: selected
# architecture lacks an FPU". It is the default of the compiler, so the baseline does not change.
case $(uname -m) in
    x86_64) arch=x86-64;;
    aarch64|arm64) arch=armv8-a;;
    armv7l|armv8l) arch=armv7-a+fp;;
    *) arch=native;;
esac

# the flags of the hardening, for monero-project and monero-cpp
# shellcheck source=bin/hardening_flags.sh
. "$root/bin/hardening_flags.sh"

openssl_args=()
if [ -n "${OPENSSL_ROOT_DIR:-}" ]; then
    openssl_args+=(-DOPENSSL_ROOT_DIR="$OPENSSL_ROOT_DIR")
fi

# in a subshell, so that the flags of the sanitizer are not the ones of monero-cpp when it is not built with it
build_monero_project() (
    local build_type=Release
    if [ "$variant" != release ]; then
        build_type=RelWithDebInfo
    fi
    if [ "$variant" = tsan ]; then
        # the frame pointers give the stacks of the reports
        export CFLAGS="${CFLAGS:-} -fsanitize=thread -fno-omit-frame-pointer"
        export CXXFLAGS="${CXXFLAGS:-} -fsanitize=thread -fno-omit-frame-pointer"
    fi
    # monero-project picks ccache up on its own
    cd "$root/external/monero-cpp/external/monero-project"
    mkdir -p "build/$variant"
    cd "build/$variant"
    cmake -DSTATIC=ON -DARCH="$arch" -DBUILD_64=ON -DCMAKE_BUILD_TYPE="$build_type" ${openssl_args[@]+"${openssl_args[@]}"} ../../
    make -j"$jobs" wallet cryptonote_protocol
)

build_monero_cpp() {
    # monero-cpp has to be told to use it
    local build_dir="$root/external/monero-cpp/build"
    local source_dir=..
    local cmake_args=(${openssl_args[@]+"${openssl_args[@]}"})
    if [ "${SANITIZE:-}" = thread ]; then
        # the sanitizer only for monero-cpp, which is where its threads are; the symbols are for the stacks of its reports. It is a folder
        # of its own, because the objects of the other build do not have it
        build_dir="$root/build-tsan-monero-cpp"
        source_dir="$root/external/monero-cpp"
        export CFLAGS="${CFLAGS:-} -fsanitize=thread -fno-omit-frame-pointer"
        export CXXFLAGS="${CXXFLAGS:-} -fsanitize=thread -fno-omit-frame-pointer"
        cmake_args+=(-DCMAKE_BUILD_TYPE=RelWithDebInfo)
    fi
    mkdir -p "$build_dir"
    cd "$build_dir"
    if command -v ccache > /dev/null 2>&1; then
        cmake_args+=(-DCMAKE_C_COMPILER_LAUNCHER=ccache -DCMAKE_CXX_COMPILER_LAUNCHER=ccache)
    fi
    if [ "${COVERAGE:-OFF}" = ON ]; then
        cmake_args+=(-DENABLE_COVERAGE=ON)
    else
        cmake_args+=(-DENABLE_COVERAGE=OFF)
    fi
    # the flags of the hardening (and of the sanitizer) go in the command line: the CMakeLists.txt of monero-cpp adds its own to
    # CMAKE_CXX_FLAGS before project(), where the first run has not read CXXFLAGS yet and the next ones have it in the cache, so the objects of
    # the first run did not have the flags and the second compiled them all again
    cmake_args+=(-DCMAKE_C_FLAGS="${CFLAGS:-}" -DCMAKE_CXX_FLAGS="${CXXFLAGS:-}")
    cmake "$source_dir" ${cmake_args[@]+"${cmake_args[@]}"}
    # the static library only, which is the one that the module links
    cmake --build . --target monero-cpp-static --parallel "$jobs"
}

if [ "$what" != monero-cpp ]; then
    build_monero_project
fi
if [ "$what" != monero-project ]; then
    build_monero_cpp
fi
