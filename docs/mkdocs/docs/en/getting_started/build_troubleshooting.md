---
title: Build Troubleshooting
---
# Build Troubleshooting

What goes wrong when the module is built from source, what it means, and what to do. The [dependencies](dependencies.md) and the
[options of the build](build_options.md) have the versions and the names that this page uses. For what goes wrong once the module is built
and used, see [Troubleshooting](../api/troubleshooting.md).

## The compiler is killed

`c++: fatal error: Killed signal terminated program cc1plus`, a build that stops with no error of the compiler, a machine that freezes or
a job of `earlyoom` that kills a process: the compilers that run at once took more memory than the machine has.

| What | Memory of one compiler |
| --- | --- |
| monero-project | up to 1.5 GB |
| the module | more than 2 GB |
| the module with the coverage | up to 3.5 GB |
| the deb package | 1 to 2 GB |
| the rpm package | up to 3 GB |

What to do:

- **Fewer jobs.** `JOBS=1 ./bin/build_monero_cpp.sh` for monero-project and monero-cpp, and `cmake --build build/release -j1` for the module.
  `JOBS` is 3 by default, and the number of the entry Jobs of the button Build of VS Code is what its tasks use. In a container for the
  packages, `-e JOBS=2` to `docker run`.
- **No precompiled header.** `-DUSE_PCH=OFF`, the default of CMake: making it takes 1 to 3 GB of memory, more with the symbols of a debug build.
- **A lower priority**, so the machine stays usable: `nice -n 19` before the command, as the tasks of VS Code have it.
- **Swap**, if the machine has none.

A slow build with one job is better than one that is killed: the module of the coverage build took 18 minutes with one.

## Configuring

| What happens | Why | What to do |
| --- | --- | --- |
| `external/monero-cpp/CMakeLists.txt` or a file of monero-project is not there | the submodules were not cloned | `git submodule update --init --recursive`, or `./bin/update_submodules.sh`. Clone with `--recurse-submodules` |
| `Could not find a package configuration file provided by "pybind11"` | pybind11 is not installed for the Python of the path | `pip install -r requirements-build.txt`, or `-Dpybind11_DIR="$(python3 -m pybind11 --cmakedir)"` of the Python that has it |
| CMake does not find `Python3` with `Development.Module`, or its include directory | the headers of Python are not installed | `python3-dev` on Debian and Ubuntu, `python3-devel` on Fedora |
| Boost is not found, or is older than the least version | the development packages of Boost are not installed, or are old | the packages of the [table](dependencies.md#what-the-build-needs); on macOS `./bin/install_boost_macos.sh`, which installs Boost 1.85 |
| `net_ssl.cpp` of monero-project does not compile, with an error about `X509_NAME` | the OpenSSL is 4, which monero does not build with (nor does Boost 1.85) | OpenSSL 3: `openssl3-devel` on Fedora 45 and later, `openssl@3` on macOS with `OPENSSL_ROOT_DIR` set to it and `brew unlink openssl@4` |
| `libsodium.a` or a static library of Boost is not found, on Fedora | monero is built with `STATIC=ON`, and Fedora has the static libraries in packages of their own | `libsodium-static` and `boost-static` |
| `The current CMakeCache.txt directory ... is different than the directory ... where CMakeCache.txt was created` | the folder was moved or renamed, or it was configured through a link | remove it and configure again: `rm -rf build/release`. The scripts take the path of the disk, without links, for this |
| `No CMAKE_BUILD_TYPE given, using Release` | it is not an error: a build with no type is `Release` | nothing; give `-DCMAKE_BUILD_TYPE=Debug` for a debug build |

## Linking and running

| What happens | Why | What to do |
| --- | --- | --- |
| `Illegal instruction` when the module runs | monero was built with `-march=native` on a machine with newer instructions, and the objects were restored by ccache or shipped to another | build monero-project with `./bin/build_monero_cpp.sh`, which builds for a baseline of the architecture (`x86-64`, `armv8-a`, `armv7-a+fp`), or give monero-project `-DARCH=x86-64` (or the one of your CPU) |
| `undefined symbol` when the module is imported, after `git pull` | the submodules moved and the module links what monero-cpp had before | build monero-cpp and then the module again |
| `ModuleNotFoundError: No module named 'monero'` | `PYTHONPATH` is not the folder of the module, or the module is for another Python: `monero.cpython-312-...so` is for 3.12 | `export PYTHONPATH="$PWD/build/release"`, the other variants are in [the folders](build_options.md#the-folders); and build it with the Python that runs it |
| The signatures of the stubs do not match what `bin/lint_bindings.py` finds | the pybind11 is not 2.13.6, which writes the signatures differently | use the one of `requirements-build.txt` |

## Slow builds

- **ccache does not hit.** The choice of `USE_CCACHE` stays in the `CMakeCache.txt` of the folder: a build configured once with it off goes on
  without it, so give `-DUSE_CCACHE=ON` again. The view of ccache of the status bar of VS Code shows which folders use it. A source that
  uses the precompiled header is not cached.
- **The first build after a change of flags compiles everything again**: `USE_PCH`, `BINDINGS_O1`, `ENABLE_LTO`, `CMAKE_BUILD_TYPE`.
- **monero-cpp is compiled again** when you switch between the release, the debug and the coverage builds: they share its folder, see
  [the folders](build_options.md#the-folders).
- **armhf under QEMU** is slow to compile and to link. Some 64 bit arm machines run a 32 bit container natively, and the ones that can not
  need QEMU, as CI does for the packages.

## Platforms

| What happens | Why | What to do |
| --- | --- | --- |
| On armhf in a container, `cmake` and `configure` think the machine is `aarch64` | a 32 bit container on a 64 bit kernel still reports it | run the build with `bin/linux32_if_needed.sh`, as the packages do |
| `pip install .`: `externally-managed-environment` | the Python of the system does not take `pip` installs | a virtual environment (`./bin/setup_venv.sh`), or `--break-system-packages` |
| `pip install .` needs the network | the build isolation of `pip` downloads scikit-build-core and pybind11 | install `requirements-build.txt` and give `--no-build-isolation`, as the packages do, or build with `cmake` as above |
| The packages of MSYS2 are not found, or are of another version | the repository of MSYS2 drops and changes them | `./bin/install_msys2_pins.sh <group>`, see [Windows](dependencies.md#windows) |
| On macOS, brew builds `openssl@4`, `xz` or `cmake` from source | a formula has no bottle for the machine, as on Intel | `brew install --force-bottle`, as CI does, makes it fail at once; CI is Apple silicon only |

## Still stuck

Give the output of the failing command (the whole of it: the line of the error and the ones before), the output of
`./bin/show_versions_linux.sh` on Debian and Ubuntu, and `git submodule status --recursive`, in an
[issue](https://github.com/libmonero/monero-python/issues){ target="_blank" rel="noopener" }. The logs of the jobs of CI print the same
versions, to compare.
