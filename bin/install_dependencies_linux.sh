#!/usr/bin/env bash
# The packages of apt for the Linux build of build-linux.yml, and for the tests of test-unit.yml and test-integration.yml. Two lists:
#
#   bin/install_dependencies_linux.sh        to build: the compiler, the development packages of monero-project, monero-cpp and the module,
#                                            ccache, lcov and python3-venv (the virtual environment of bin/setup_venv.sh). It is what the README
#                                            asks for
#   bin/install_dependencies_linux.sh test   to run the module: the shared libraries that it is linked to (the boost, protobuf and sodium
#                                            ones) and lcov, which every job of the tests uses for its coverage
#
# lcov comes with libjson-xs-perl. It is not a dependency of lcov, which only needs libjson-perl, and without it (the packages are installed
# with --no-install-recommends, in containers that have nothing else) lcov reads the output of gcov with the JSON::PP of Perl, 10 times slower:
# the capture of the coverage of the bindings took 15 seconds with the other one and 159 with it, on a laptop, and the step of the container of
# armhf, which has nothing else, was still running after 15 minutes when the same step of the other Linux jobs took 20 seconds.
#
# What the module is linked to has to be the same in both, so that it finds at run time what it was linked to: the jobs of the tests run on the
# module that build-linux.yml built, with the libraries that the same archive of the distribution has.
#
# Not in them, because no target that the build asks for uses them: doxygen and graphviz (the documentation of monero-project, 160 MB of
# the 366 that the packages took in a clean Ubuntu 24.04), qttools5-dev-tools (the translations of its GUI, 110 MB), the packages of the
# deb build (debhelper and python3-all, which debian/build.sh installs in its own containers) and the ones that unbound, which is built
# from source, does not use (autoconf, libtool, gperf, libevent-dev, nettle-dev).
set -euo pipefail

build_packages=(
  build-essential
  cmake
  pkg-config
  libssl-dev
  libzmq3-dev
  libunbound-dev
  libsodium-dev
  libunwind8-dev
  liblzma-dev
  libreadline6-dev
  libexpat1-dev
  libpgm-dev
  libhidapi-dev
  libusb-1.0-0-dev
  libprotobuf-dev
  protobuf-compiler
  libudev-dev
  libboost-chrono-dev
  libboost-date-time-dev
  libboost-filesystem-dev
  libboost-locale-dev
  libboost-program-options-dev
  libboost-regex-dev
  libboost-serialization-dev
  libboost-system-dev
  libboost-thread-dev
  python3
  python3-dev
  python3-pip
  python3-venv
  ccache
  git
  curl
  wget
  lcov
  libjson-xs-perl
)

# the libraries that the module of build-linux.yml has in NEEDED (readelf -d build/release/monero*.so), and python and lcov, which the tests use
test_packages=(
  libboost-chrono1.83.0t64
  libboost-filesystem1.83.0
  libboost-program-options1.83.0
  libboost-serialization1.83.0
  libboost-thread1.83.0
  libhidapi-libusb0
  libprotobuf32t64
  libsodium23
  libssl3t64
  libusb-1.0-0
  python3
  python3-pip
  lcov
  libjson-xs-perl
)

case "${1:-build}" in
  build) packages=("${build_packages[@]}");;
  test) packages=("${test_packages[@]}");;
  *) echo "usage: $0 [build|test]" >&2; exit 1;;
esac

# the containers of CI are root and have no sudo
sudo=()
if [ "$(id -u)" -ne 0 ]; then
  sudo=(sudo)
fi
# apt already tries 3 times, in 7 seconds, and a lookup of the DNS that failed for longer, which CI has had, failed the job: 6 tries wait
# a minute
"${sudo[@]}" apt-get -o Acquire::Retries=6 update
"${sudo[@]}" apt-get -o Acquire::Retries=6 install -y --no-install-recommends "${packages[@]}"
