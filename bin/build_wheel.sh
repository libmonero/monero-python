#!/usr/bin/env bash
# Builds the wheel of the module and repairs it for the system that builds it, with the tool that CI uses there: the libraries that the module
# links are copied into the wheel, so that it runs on a machine that has none of them. The one that the button Build of VS Code runs (Wheel).
#
#   bin/build_wheel.sh              the wheel for the Python of the environment (PYTHON, python3 by default), written to wheelhouse/
#   bin/build_wheel.sh 3.12         the wheel for Python 3.12 on Linux, as CI builds the ones of its release, see below
#
#   Linux    auditwheel (with its patchelf): the libraries go to monero.libs/ and the wheel gets the tag manylinux_<glibc>_<arch> of the
#            glibc that the module needs. What is built on a system has the glibc of it, so a wheel that runs on others is built on the oldest
#   macOS    delocate: the libraries go to monero.dylibs/
#   Windows  delvewheel, in an MSYS2 shell: the DLLs of the MinGW that the shell is of go next to the module
#
# The tools are the ones of requirements-build.txt, which bin/setup_venv.sh installs: the script stops before it builds if the one of the
# system is not in the PATH of the Python. monero-project and monero-cpp have to be built before (bin/build_monero_cpp.sh).
#
# With a version of Python (Linux only) the Python is not the one of the system: uv downloads a standalone build of it, the same in every
# container, and the script makes an environment of it with requirements-build.txt, in TOOLS_DIR. It is how CI builds the wheels of Linux, one
# for each version, in a container of Ubuntu 22.04 (glibc 2.35, the oldest release that the packages are built for): the wheel is tagged
# manylinux_2_35 and no other, so that its name says where it was built and tested, and auditwheel fails if the module needs a newer glibc, or
# a newer libstdc++ than the tag allows. It needs python3-venv, to install uv, and the network.
#
#   PYTHON      the interpreter, when there is no version: python3 by default
#   ENABLE_LTO  OFF builds the module without link-time optimization, anything else with it, as CMakeLists.txt does. CI sets OFF for what is not
#               a release: it makes the link longer
#   BUILD_DIR   keep the build in this folder, from the root of the repository, so that the next one only compiles what changed. The default is a
#               temporary folder of scikit-build-core, which is built from scratch each time (with ccache, mostly hits)
#   JOBS        the parallel jobs of the build, the cpus of the machine by default
#   WHEELHOUSE  where the repaired wheel is written, wheelhouse in the root of the repository by default
#   TOOLS_DIR   with a version of Python: where uv, the Pythons that it downloads and their environments go, $TMPDIR/monero-python-wheel-tools by
#               default. The environment of a version is made again each time
set -euo pipefail

root=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd -P)
cd "$root"

version=${1:-}
if [ -n "$version" ] && ! [[ "$version" =~ ^3\.[0-9]+$ ]]; then
    echo "usage: $0 [python-version]    the version of Python, as 3.12" >&2
    exit 2
fi

wheelhouse=${WHEELHOUSE:-$root/wheelhouse}
lto=${ENABLE_LTO:-ON}
[ "$lto" = OFF ] || lto=ON
system=$(uname -s)
machine=$(uname -m)

# pip and uv download, and a lookup of the DNS that fails on a runner would fail the whole job: bin/retry.sh runs them again
retry="$root/bin/retry.sh"

# the Python of the wheel: the one of the environment, or the one that uv downloads
if [ -z "$version" ]; then
    python=${PYTHON:-python3}
    command -v "$python" > /dev/null || { echo "$python is not in the PATH" >&2; exit 1; }
    plat=
else
    [ "$system" = Linux ] || { echo "a version of Python is for Linux, where uv downloads it" >&2; exit 1; }
    case "$machine" in
        x86_64|aarch64) ;;
        *) echo "the wheels of Linux are built for x86_64 and aarch64, not $machine" >&2; exit 1;;
    esac
    plat="manylinux_2_35_$machine"
    tools=${TOOLS_DIR:-${TMPDIR:-/tmp}/monero-python-wheel-tools}
    env_dir="$tools/env-$version"

    # uv keeps its Pythons and its cache in the folder of the tools, and uses its own Pythons only: the 3.10 of Ubuntu 22.04 would be another
    # build of it than the 3.10 of the other releases, with a Debian patch to the paths
    export UV_PYTHON_INSTALL_DIR="$tools/python" UV_CACHE_DIR="$tools/cache" UV_PYTHON_PREFERENCE=only-managed

    # uv, at the version of requirements-build.txt, in an environment of the system Python of its own
    if ! [ -x "$tools/uv/bin/uv" ]; then
        uv_requirement=$(sed -n 's/^\(uv==[0-9][0-9.]*\).*/\1/p' requirements-build.txt)
        [ -n "$uv_requirement" ] || { echo "uv has no version in requirements-build.txt" >&2; exit 1; }
        python3 -m venv "$tools/uv"
        "$retry" "$tools/uv/bin/pip" install --quiet "$uv_requirement"
    fi

    # pybind11 and scikit-build-core to build the module, and the tool that repairs it
    rm -rf "$env_dir"
    "$retry" "$tools/uv/bin/uv" venv --seed --python "$version" "$env_dir"
    "$retry" "$env_dir/bin/pip" install --quiet -r requirements-build.txt
    python="$env_dir/bin/python"
fi

# the tools that were installed next to the Python (in its virtual environment) are not in the PATH of a script that does not activate it:
# auditwheel runs the patchelf that pip installed there
python_dir=$(dirname "$(command -v "$python")")
export PATH="$python_dir:$PATH"

# the tool that repairs the wheel on this system. What is not there stops the script now, and not after the build
case "$system" in
    Linux) tool=auditwheel; probe=(auditwheel --version) ;;
    Darwin) tool=delocate; probe=(delocate-wheel --version) ;;
    MINGW* | MSYS* | CYGWIN*) tool=delvewheel; probe=("$python" -m delvewheel --version) ;;
    *) echo "no wheel for $system" >&2; exit 1 ;;
esac
if ! "${probe[@]}" > /dev/null 2>&1; then
    echo "$tool is not installed for $python: pip install -r requirements-build.txt (bin/setup_venv.sh makes an environment with it)" >&2
    exit 1
fi
if [ "$system" = Linux ] && ! command -v patchelf > /dev/null; then
    echo "patchelf is not in the PATH, auditwheel needs it: pip install -r requirements-build.txt" >&2
    exit 1
fi

# the workspace of a runner belongs to another user than root, and git refuses a repository of another user. The environment is only for this
# process, git config would change the one of whoever runs the script
export GIT_CONFIG_COUNT=1 GIT_CONFIG_KEY_0=safe.directory GIT_CONFIG_VALUE_0='*'

# the module, in a wheel with the tag of the platform that it was built on (linux_<arch>), which the repair changes
built=$(mktemp -d "${TMPDIR:-/tmp}/monero-python-wheel.XXXXXX")
trap 'rm -rf "$built"' EXIT
settings=(-C "cmake.define.ENABLE_LTO=$lto" -C cmake.define.USE_CCACHE=ON)
if [ -n "${BUILD_DIR:-}" ]; then
    settings+=(-C "build-dir=$BUILD_DIR")
fi
export CMAKE_BUILD_PARALLEL_LEVEL=${JOBS:-$(getconf _NPROCESSORS_ONLN)}

# what the build is made with, at the top of the log: the versions that decide the result (a pybind11 of another version writes other
# signatures, a newer scikit-build-core another default), and the settings that this run was given
say() { printf '\n==> %s\n' "$*"; }
say "the wheel for $("$python" -c 'import platform; print(platform.python_implementation(), platform.python_version())') ($python) on $system $machine"
echo "settings: LTO=$lto, jobs=$CMAKE_BUILD_PARALLEL_LEVEL, build in ${BUILD_DIR:-a temporary folder}, wheelhouse $wheelhouse${plat:+, tag $plat}"
echo "tools: $("$python" -m pip list --format=freeze 2> /dev/null | grep -iE '^(pybind11|scikit-build-core|setuptools|wheel|auditwheel|patchelf|delocate|delvewheel)==' | tr '\n' ' ' || true)"

# -v: pip shows the output of the build backend only when it fails, so without it nothing is seen of a build of minutes (not even in CI) and
# build.verbose of pyproject.toml is of no use: with it the configure of cmake, the progress of ninja and the command of each compiler
say "building the module"
build_started=$SECONDS
"$python" -m pip wheel . -w "$built" --no-build-isolation -v "${settings[@]}"
echo "the module was built in $((SECONDS - build_started)) s"

# repaired in a folder of its own: the wheelhouse may have the wheels of other versions of Python, or an older build. The tools say which
# libraries they copy (auditwheel does without a flag, with -v it prints what its search of the libraries does, thousands of lines)
repaired="$built/repaired"
say "repairing the wheel"
repair_started=$SECONDS
case "$system" in
    Linux) auditwheel repair ${plat:+--plat "$plat"} -w "$repaired" "$built"/monero-*.whl ;;
    Darwin) delocate-wheel -v -w "$repaired" "$built"/monero-*.whl ;;
    # the DLLs of the MinGW of the shell: the folder of its compiler
    *) "$python" -m delvewheel repair -v "$built"/monero-*.whl -w "$repaired" --add-path "$(cygpath -w "${MINGW_PREFIX:?run it in a MINGW shell of MSYS2}/bin")" ;;
esac
echo "the wheel was repaired in $((SECONDS - repair_started)) s"

# auditwheel also adds the tags of the older glibc that the wheel is eligible for (manylinux_2_34 as well: what is built on glibc 2.35 uses the
# symbols of 2.34, and seldom one of 2.35). The wheel of CI is built on 2.35 and tested on 2.36, so its name says that and no other: a single tag
if [ -n "$plat" ]; then
    for wheel in "$repaired"/monero-*.whl; do
        "$python" -m wheel tags --platform-tag "$plat" --remove "$wheel"
    done
fi
if [ "$system" = Linux ]; then
    auditwheel show "$repaired"/monero-*.whl
fi

mkdir -p "$wheelhouse"
cp -- "$repaired"/monero-*.whl "$wheelhouse"/
ls -l "$wheelhouse"
