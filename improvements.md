# Build time improvements

What is left to do to make monero-python build faster, mostly in CI. State of 2026-12-09, `main` at `8d7291e`. The line numbers are those of that commit, but for [CMakeLists.txt](CMakeLists.txt) and the sources of [src/cpp](src/cpp), which are those of the branch `build/types-constructor`.

Already applied, so not listed below: the coverage build of the module is cached by ccache, no LTO in the coverage build and in the static unbound, parallel compiles, only the static monero-cpp, parallel LTO in the deb packages (commits `d0da0e4`, `967c81f`, `fb554db`, `a6e2c31` on `main`), and, on the branch `build/types-constructor` (not merged), the option `USE_PCH` (`547055d`), the keyword functions out of the header that every source included (`45810ae`) and the layout of the sources of the bindings, below. The Linux build job of `ci.yml` takes 3.3 minutes on `main` ([run 48341747337](https://github.com/libmonero/monero-python/actions/runs/48341747337)), where it took 7 to 9. A whole CI run does not get much shorter: the integration tests take 48 minutes.

The layout of the sources of the bindings (on the same branch): each part of the module (`common`, `daemon`, `wallet`, `utils`) registers its own classes in a `py_monero_register_*` function and binds them in a `py_monero_bind_*` one, and a source only includes the headers of what it binds. `py_monero_types.h`, which had a struct with a handle of every class and so every header of monero-cpp, is gone: [py_monero_helpers.h](src/cpp/py_monero_helpers.h) has what all of them share, and the full wallet has a source of its own ([py_monero_wallet_full_bindings.cpp](src/cpp/wallet/py_monero_wallet_full_bindings.cpp)), the only one that includes `wallet2.h`. A class that is registered in one source and bound in another is taken back with `registered_class`, which was tried with pybind11 2.11.1, 2.13.6 and 3.0.1. Measured with GCC 13, one job, pybind11 2.13.6, the flags of Release without LTO and without the precompiled header: 262 s of CPU for the whole module against 271 s before (3% less, which is within the noise), the longest source 67 against 76 s and the largest memory 2.5 against 2.9 GB. The parsing of the headers is 30 to 40% less in each source, but the registration of the classes did not go away, it moved from `py_monero.cpp` (23 to 5 s) to the sources of each part, and the full wallet source parses `wallet2.h` by itself (17 s). What it changes is that a change to `py_monero_wallet.h` or to the keywords of the wallet no longer makes the sources of the common and daemon parts compile again, which ccache sees, and that the precompiled header is half of what it was. The module of the new layout has the same names, bases and docstrings as the one before, in each of its 114 names. It is what the next changes need: with the headers of before, cutting a large source in two made each half parse them again.

## Summary

| # | Change | Where | Cost today |
| --- | --- | --- | --- |
| 1 | Let ccache cache monero-cpp in the coverage build | monero-cpp, then here | its 12 files, compiled every run: 104 to 221 s of the Linux job when measured with one job |
| 2 | Cache the static expat and unbound | Linux and macOS CI | 39 to 111 s per job |
| 3 | Leave out what the builds do not need | CI and scripts | not measured |
| 4 | The precompiled header, the part that is left | CI, packages | 239 s of the 262 s of CPU of the module with it |
| 5 | The large sources of the bindings: `BINDINGS_O1`, and what splitting them costs | `src/cpp` | three sources of 64 to 68 s each, of 262 s; with `-O1` the module is 198 s |

Suggested order, one pull request each: 1 (the pull request of monero-cpp is due anyway), then the apt packages of 3, which is the quickest, then 2.

## 1. Let ccache cache monero-cpp in the coverage build

**Problem.** ccache 4.9.1, the one of Ubuntu 24.04, does not know `-fprofile-update=atomic` and does not cache a file compiled with it. [CMakeLists.txt](CMakeLists.txt#L53-L65) gives it the flag as it is (`--ccache-skip`) for the module, but monero-cpp adds the flag in its own `CMakeLists.txt` (line 29, in the submodule at `d04eaa6`), so its files are compiled from scratch in [build-linux.yml](.github/workflows/build-linux.yml#L87) on every run. [docs/ci-ccache.md](docs/ci-ccache.md) says the same.

**Change.** The same lines in the `CMakeLists.txt` of monero-cpp, made in the fork (`~/Git/libmonero/monero-cpp`), then a pull request to woodser/monero-cpp, then an update of the submodule here:

```cmake
if(CMAKE_CXX_COMPILER_LAUNCHER MATCHES "(^|/)ccache(\\.exe)?$")
  add_compile_options(--coverage -O0 -g "SHELL:--ccache-skip -fprofile-update=atomic")
else()
  add_compile_options(--coverage -O0 -g -fprofile-update=atomic)
endif()
```

Not tried in monero-cpp. Until it is merged, `build-linux.yml` could give monero-cpp, as `CMAKE_CXX_COMPILER_LAUNCHER`, a script that runs ccache with `--ccache-skip` before the flag.

**Check after.** The ccache summary of the job counts 12 more cacheable calls, nearly all hits from the second run. Pull requests only read the cache, so the gain starts once a run of `main` has saved it. Compare the coverage totals of monero-cpp with an earlier run.

## 2. Cache the static expat and unbound

**Problem.** The Linux build compiles expat and unbound every time ([build-linux.yml](.github/workflows/build-linux.yml#L38-L59), 39 to 46 s), and every macOS job compiles unbound from source ([build-macos.yml](.github/workflows/build-macos.yml#L77), [install_unbound_macos.sh](bin/install_unbound_macos.sh), 42 to 111 s).

**Change.** Install them in a folder of their own (`DESTDIR=...` on the install command), keep that folder with `actions/cache`, and copy it in place. The key needs the runner, the script or workflow that builds them and, on macOS, the versions of the openssl@3 and expat of brew.

**Check after.** On a cache hit the step takes a few seconds, and the hardening checks still pass.

## 3. Leave out what the builds do not need

Not measured, or without a clear fix yet.

- **Targets of monero-project.** The builds ask for `wallet` and `cryptonote_protocol` ([build-linux.yml](.github/workflows/build-linux.yml#L79), [build-macos.yml](.github/workflows/build-macos.yml#L98), [build-windows.yml](.github/workflows/build-windows.yml#L127) and [build_monero_cpp.sh](bin/build_monero_cpp.sh#L41)), and that also builds `libp2p`, which the module does not link. Check which target brings it in, and whether it and `cryptonote_protocol` can be left out. In CI monero-project comes from ccache in 10 to 80 s, so this would matter mostly for builds from scratch: the packages and a first build on a machine.
- **apt packages** (34 to 68 s, and the Linux test jobs install them too). Check whether all the ones of [install_dependencies_linux.sh](bin/install_dependencies_linux.sh) are needed, such as `doxygen` (line 38), `graphviz` (line 39) and `qttools5-dev-tools` (line 21).
- **Windows dependencies.** Installing MSYS2 and the pinned packages ([build-windows.yml](.github/workflows/build-windows.yml#L46-L97)) takes 2 to 2.5 minutes of a job of 4 to 8 minutes.

## 4. The precompiled header, the part that is left

`USE_PCH` ([CMakeLists.txt](CMakeLists.txt#L49), [line 393](CMakeLists.txt#L393)) is off by default and only the two build tasks of VS Code turn it on. It precompiles [py_monero_helpers.h](src/cpp/py_monero_helpers.h), which every source includes: pybind11 and the headers of monero-cpp that all of them need, not `wallet2.h`. With GCC 13, pybind11 2.13.6 and the flags of Release, the whole module (one job, one run each) took 239 s of CPU with it, the file included, and 262 s without it (9% less). The front end of a source (`-fsyntax-only`) takes 27 to 53% less. The file is 0.47 GB and needs 1.1 GB of memory to make, where the one of the layout before was 0.86 GB and 2.4 to 2.6 GB. The three large sources (`common`, `daemon` and `wallet`) gain little: most of their compile is the instantiation and the optimization of templates, which it does not touch. What is left:

- **ccache.** It can not use a precompiled header as it is ("Could not use precompiled header" in its statistics), so those files are not cached. Its manual has the settings (`sloppiness = pch_defines,time_macros` and `-fpch-preprocess`), not tried. Until they are, keep it off in CI: the cache of `main` is what makes the Linux job take 3.3 minutes.
- **Where it would help.** Only on a cache miss, so mostly the packages (deb and rpm, which build from scratch) and local builds. The memory to make the file (1.1 GB) has to be checked on the runners and in the containers, armhf under qemu included.
- **Other compilers.** Windows (MinGW), macOS and clang were not tried. The build in Debug only configured and made the file, it was not timed.

## 5. The large sources of the bindings

`py_monero_common_bindings.cpp`, `py_monero_daemon_bindings.cpp` and `py_monero_wallet_bindings.cpp` take 64, 68 and 66 s of the 262 s of CPU of the module and 2.0 to 2.5 GB of memory each, the other five 5 to 17 s and 0.3 to 1.3 GB. Two ways to make them cheaper were tried, with GCC 13, pybind11 2.13.6, one job.

- **`-O1`: the option `BINDINGS_O1` ([CMakeLists.txt](CMakeLists.txt)), off by default.** The sources of the module are glue between python and monero-cpp, which is compiled apart, so most of what `-O3` spends there is the inlining of the templates of pybind11 and boost. With `-O1` the module took 198 s of CPU against 262 s (24% less; with the precompiled header 188 s against 239 s). The three large sources went to 52, 44 and 39 s (17, 35 and 40% less), the memory of a source did not change. The unit tests pass (1115). The price is at run time, measured with loops that do nothing but cross from python to c++ (the worst case: 30k `MoneroTx` built and set, 300k reads and writes of a field, a `VectorUint64` of a million items, `in` and `count` on a vector of 1500 txs, 30k `is_valid_address`): 1 to 18% slower, 3 to 9% in most, and nothing next to a call to a daemon or a wallet. It is off because it changes what is shipped: it is the maintainers' call whether the packages and the wheels get it, local builds and the VS Code tasks can have it with `-DBINDINGS_O1=ON` now. `-Os` took 13% less in an earlier try on the wallet bindings only, so `-O1` it is. It is for the whole target, because a precompiled header made with another `-O` is not the same as the one that the sources use. Not for MSVC, coverage and ThreadSanitizer builds.
- **Splitting them does not pay on four cores (tried, not applied).** The 18 `py::bind_vector` are 65 of the 108 s of the common bindings before the layout (`compare_by_value` removes at run time the five methods that `bind_vector` instantiated for the 13 vectors of `shared_ptr`, and defines them again). They were moved to three sources of 5 to 8 vectors each (numbers, strings and small values of the wallet; the objects of the daemon; the ones of the wallet), alternating the old and the new, on a quiet machine: the old common source took 70 to 74 s and the new one with the three took 117 to 129 s (95 s with the precompiled header), that is 49 s more (24 s with it). The memory of a source went from 2.3 to 1.3 GB and the longest from 74 to 37 s (72 to 28 s). Each source parses the headers again (about 11 s, 2 with the precompiled header) and instantiates again the templates of `bind_vector` and of the casters that the 18 vectors of one source shared. A build with four jobs takes about the larger of the total CPU divided by four and of the longest source: the first is 65 s today, the second 67, so a shorter longest source gains nothing, and the CPU that it adds costs. It would pay with more than four cores, or where the three compilers at once (7 GB and more) are what runs out. The same goes for the two big functions, `py_monero_bind_wallet` (1200 lines) and `py_monero_bind_daemon` (1000): every source added costs its headers and what its pieces shared, and they were not tried. What would lower the cost is fewer instantiations, not more sources: for example not letting `bind_vector` instantiate the five methods that `compare_by_value` replaces, which needs the internals of pybind11, so it would have to be checked in each version that `pyproject.toml` allows.

## Measuring on a laptop

The CPU times of a compile are useless when the machine is loaded: the same file went from 50 to 140 s between two runs. Compare the memory column of `-fsyntax-only -ftime-report`, which does not change, or run when the load is low. `earlyoom` ends `cc1plus` when the available memory is under 6% and the swap under 40% free, so close the heavy applications, and the virtual machines, before making a precompiled header.

## Sources

CI runs [46204666790](https://github.com/libmonero/monero-python/actions/runs/46204666790) (dependency update), [45996454162](https://github.com/libmonero/monero-python/actions/runs/45996454162) (push to main) and [46088838050](https://github.com/libmonero/monero-python/actions/runs/46088838050) (light wallet PR) of `ci.yml`, and [46210056696](https://github.com/libmonero/monero-python/actions/runs/46210056696) of `build-deb.yml`, from before the changes that are applied: the times of the items above come from them. [48341747337](https://github.com/libmonero/monero-python/actions/runs/48341747337) is the run of `main` of 2026-12-09. The times of the precompiled header were measured on 2026-12-09 on a laptop with GCC 13.3, one source at a time, at a low priority.
