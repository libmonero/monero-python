# Build time improvements

What is left to do to make monero-python build faster, mostly in CI. State of 2026-12-09, `main` at `8d7291e`. The line numbers are those of that commit, but for [CMakeLists.txt](CMakeLists.txt) and [py_monero_types.h](src/cpp/py_monero_types.h), which are those of the branch `build/types-constructor`.

Already applied, so not listed below: the coverage build of the module is cached by ccache, no LTO in the coverage build and in the static unbound, parallel compiles, only the static monero-cpp, parallel LTO in the deb packages (commits `d0da0e4`, `967c81f`, `fb554db`, `a6e2c31` on `main`), and, on the branch `build/types-constructor` (not merged), the constructor of `PyMoneroTypes` in `py_monero.cpp` and the option `USE_PCH` (`8233992`, `547055d`). The Linux build job of `ci.yml` takes 3.3 minutes on `main` ([run 48341747337](https://github.com/libmonero/monero-python/actions/runs/48341747337)), where it took 7 to 9. A whole CI run does not get much shorter: the integration tests take 48 minutes.

## Summary

| # | Change | Where | Cost today |
| --- | --- | --- | --- |
| 1 | Let ccache cache monero-cpp in the coverage build | monero-cpp, then here | its 12 files, compiled every run: 104 to 221 s of the Linux job when measured with one job |
| 2 | Cache the static expat and unbound | Linux and macOS CI | 39 to 111 s per job |
| 3 | Leave out what the builds do not need | CI and scripts | not measured |
| 4 | The precompiled header, the part that is left | CI, packages | not measured |
| 5 | Move the keyword functions out of `py_monero_types.h` | `src/cpp` | not measured |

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

`USE_PCH` ([CMakeLists.txt](CMakeLists.txt#L41), [line 365](CMakeLists.txt#L365)) is off by default and only the two build tasks of VS Code turn it on. With GCC 13 and the flags of Release, one source each: `py_monero_utils_bindings.cpp` took 18.8 and 20.8 s of CPU without it and 10.7 and 12.6 s with it (41% less), `py_monero_common_bindings.cpp` 67 s and 50 s (26% less, one run, with the load of the machine rising). The file is 0.9 GB (1 GB with the symbols) and needs 2.4 to 2.6 GB of memory to make. What is left:

- **ccache.** It can not use a precompiled header as it is ("Could not use precompiled header" in its statistics), so those files are not cached. Its manual has the settings (`sloppiness = pch_defines,time_macros` and `-fpch-preprocess`), not tried. Until they are, keep it off in CI: the cache of `main` is what makes the Linux job take 3.3 minutes.
- **Where it would help.** Only on a cache miss, so mostly the packages (deb and rpm, which build from scratch) and local builds. The memory to make the file has to be checked on the runners and in the containers, armhf under qemu included.
- **Other compilers.** Windows (MinGW), macOS and clang were not tried. The build in Debug only configured and made the file, it was not timed.

## 5. Move the keyword functions out of `py_monero_types.h`

The header also defines nine `inline auto ..._keywords()` functions ([lines 209 to 340](src/cpp/py_monero_types.h#L209)) that build the keyword arguments of the constructors. The five sources that include the header compile all of them, and each is called by one or two: the daemon bindings (`monero_tx`, `monero_daemon_update_check_result`, `monero_block_header`, `monero_output`, `monero_rpc_payment_info`), the wallet bindings (`monero_check`, `monero_transfer`, `monero_output_wallet`, `monero_tx_wallet`) and the common ones (`monero_rpc_payment_info`). `monero_tx_wallet_keywords` and `monero_output_wallet_keywords` also use `monero_tx_keywords` and `monero_output_keywords` inside the header, so those stay together.

They could go to a header of their own, included only by the sources that call them. With the precompiled header the front end of `py_monero_utils_bindings.cpp` still allocates 507 MB (1924 MB without it), nearly all of it template instantiation: how much of that these functions are was not measured. Measure one file with `-fsyntax-only -ftime-report` before and after.

## Measuring on a laptop

The CPU times of a compile are useless when the machine is loaded: the same file went from 50 to 140 s between two runs. Compare the memory column of `-fsyntax-only -ftime-report`, which does not change, or run when the load is low. `earlyoom` ends `cc1plus` when the available memory is under 6% and the swap under 40% free, so close the heavy applications, and the virtual machines, before making a precompiled header.

## Sources

CI runs [46204666790](https://github.com/libmonero/monero-python/actions/runs/46204666790) (dependency update), [45996454162](https://github.com/libmonero/monero-python/actions/runs/45996454162) (push to main) and [46088838050](https://github.com/libmonero/monero-python/actions/runs/46088838050) (light wallet PR) of `ci.yml`, and [46210056696](https://github.com/libmonero/monero-python/actions/runs/46210056696) of `build-deb.yml`, from before the changes that are applied: the times of the items above come from them. [48341747337](https://github.com/libmonero/monero-python/actions/runs/48341747337) is the run of `main` of 2026-12-09. The times of the precompiled header were measured on 2026-12-09 on a laptop with GCC 13.3, one source at a time, at a low priority.
