## ccache in CI

The workflows keep a ccache directory (`.ccache` in the workspace) between runs so monero-project doesn't get rebuilt from scratch every time. This is what to expect from it and where it stops helping.

### How it's wired

- monero-project already uses ccache on its own (`USE_CCACHE`, `FindCcache`). Nothing is passed to it. Don't set `CMAKE_CXX_COMPILER_LAUNCHER` in the environment for that step, it would be wrapped twice.
- monero-cpp is a submodule and doesn't know about ccache. The workflows and `bin/build_monero_cpp.sh`, which the deb and rpm packages use, pass `-DCMAKE_C_COMPILER_LAUNCHER=ccache -DCMAKE_CXX_COMPILER_LAUNCHER=ccache` when configuring it.
- monero-python picks ccache up itself if it finds it. `-DUSE_CCACHE=OFF` turns that off. A launcher passed on the command line or in the environment wins.
- `CCACHE_DIR` is `.ccache`, `CCACHE_MAXSIZE` is 500M per job, the rpm packages too: the objects of monero-project alone are about 490 MB, and with less the oldest are deleted for the newest while a build reads them in the same order every time, so a cache that is too small hits nothing.

### Where the cache lives

- The key is `ccache-<name>`, and saving replaces the entry. The local actions `.github/actions/restore-ccache` and `.github/actions/save-ccache` do both, the builds only give them the key. A restore also takes the newest `ccache-<name>_*`, the keys of before, with the `_` so that a name does not take the entries of one that it is a prefix of (`macos-15` was one of `macos-15-intel`).
- Each build has its own cache: Linux, Windows (64 and 32 bit, `ccache-windows` and `ccache-windows-x86`) and macOS (one for each runner) in `ci.yml`, and the packages one per release and arch (`ccache-deb-<release>-<arch>` and `ccache-rpm-<release>-<arch>`). The wheels of Linux have none, they read the one of the deb package of jammy (see below). The tests do not compile, they use what the builds uploaded.
- Pull requests only restore. Pushes to main and manual runs (`workflow_dispatch`) save. This is on purpose, see quota below. The packages workflow runs on every run of CI, pull requests included (ci.yml calls it), and follows the same rule.
- A cache saved on a branch is only visible to that branch. Main's caches are visible to everyone, so a pull request starts from main's.
- Saving deletes only the entry of the same key and of the ref that is running (the API call has a `ref`): deleting by key alone removes the entries of every ref, and a manual run on a branch would take away main's. A tag does not save in the packages workflow, its entry would only be readable by that tag, and the release builds from the caches of main (main builds all 21 legs, so each one has a cache).
- The save step runs after the build and before the tests, so a flaky test doesn't throw the cache away. Failed builds save too, whatever got compiled is still good.

### What isn't cached

- Coverage. `ENABLE_COVERAGE` adds `-fprofile-update=atomic`, and ccache 4.9.1 (what Ubuntu 24.04 ships) doesn't support that option. Those compiles go straight to the compiler, they don't fail. In the Linux build that's the monero-cpp files, whose `CMakeLists.txt` adds the flag as it is. The binding files are cached: our `CMakeLists.txt` gives ccache the flag with `--ccache-skip`. monero-project is built without coverage and is cached normally. Newer ccache might handle the flag, not checked.
- The three builds of Linux have the coverage, and their own caches: `ccache-linux-test` (x86_64), `ccache-linux-arm64` and `ccache-linux-armhf`.
- Don't drop the flag to get hits. The tests are multithreaded and non-atomic counters give garbage coverage. `--coverage` alone is fine with ccache, a hit restores the `.gcno` and lcov reads it as usual.

### Per platform

- Linux, deb and rpm: `CCACHE_COMPILERCHECK` is `%compiler% -dumpfullversion`, for a tag as well. The default (`mtime`) hashes the size and the mtime of the compiler, and a new build of the package of gcc, which the releases of Ubuntu publish for a fix (`13.3.0-6ubuntu2~24.04.1` to `.2` on noble, `~22.04.3` to `.4` on jammy), changes them: every object of the cache is a miss, 227 of 227 on trixie (the same gcc) and none on noble and jammy, and the armhf legs, which run with qemu, took 51 minutes for it and 3.5 with a warm cache. The version of gcc (`13.3.0`, without the suffix of the package) is what changes the code that comes out. The cost: an object can come from the previous build of the package of the same version of gcc. A tag uses the same check on purpose: the objects of one check are not found with the other (tried with ccache 4.9.1), so a release with `mtime` would miss everything that the cache of main has.
- Linux wheels: the jobs `wheel` of `build-linux.yml` build in the same container as the deb package of jammy (Ubuntu 22.04, the workspace at `/github/workspace`, the same `CCACHE_COMPILERCHECK`) and runs the same scripts for monero-project and monero-cpp, so the objects of the one are the ones of the other. Each of its ten legs (five Pythons, x86_64 and aarch64) restores `ccache-deb-jammy-amd64` or `ccache-deb-jammy-arm64` and never saves: ten more entries of up to 500 MB would be over the quota (below), and what they would add is the module, whose objects are not the same for each Python and, in a release, are not the ones of main (-O3 with link-time optimization). A step of monero-project that hits everything takes 10 seconds. The cost is a cold start whenever the cache of the deb package of jammy is gone (the first run, or after its entry expired), when each of the ten legs compiles monero-project. The static expat and unbound share the entry of the deb legs of jammy (`static-deps-jammy-<arch>-<hash>`, 3 MB).
- macOS: `CCACHE_COMPILERCHECK` is `%compiler% -v`. The default hashes mtime and size of `/usr/bin/c++`, which is a shim and stays the same when Xcode updates, so you'd keep getting objects from an old clang. Costs one extra process per compile.
- Windows: ccache comes from the rolling MSYS2 repo through `setup-msys2`, the toolchain is pinned afterwards with `pacman -U`. Since gcc 16.2.0-4 MSYS2 splits `gcc-libs` into `libgcc`, `libstdc++` and `cc-libs`, which conflict with the pinned `gcc-libs`, so the workflows remove them before the downgrade. ccache keeps working because the pinned `gcc-libs` provides `cc-libs`. `boost-libs` is pinned next to `boost` for the same reason. If ccache stops starting after you touch the pins, look there first. If it keeps being a problem, remove the ccache steps from the two Windows jobs, nothing else depends on them. The 32 bit job (MINGW32) has the ccache from the archive of the mingw32 repo, pinned with its two libraries (`bin/msys2_pins_i686.txt`): that repo has no ccache any more, and the toolchain there is the one of the repo, not pinned.
- deb and rpm: `build-packages.yml` starts one container per job with `docker run` and runs each step in it with `docker exec`. The container mounts the workspace at `/github/workspace` and gets `CCACHE_DIR=/github/workspace/.ccache` with `--env`. Files end up owned by root on the host, the cache action only reads them. The statistics are a step of their own (`ccache --show-stats` in the container, to the summary of the job), and `debian/rules` and the spec print them as well. Static expat and unbound go through ccache too (`bin/install_static_deps.sh`). The workspace is at the path that the deb legs had before the two workflows were one, which is in what ccache hashes with debug info; the rpm legs had `/workspace` and the names of their keys had `x86_64` and `aarch64` (`amd64` and `arm64` now), so they start cold once.

### The static expat and unbound

Not ccache, but the same cache of GitHub, and the same builds. The Linux build compiles expat and unbound from their sources, the macOS ones unbound, and every deb and rpm package both: 40 to 45 seconds on Linux, 40 to 110 on macOS, and 4 minutes of the 22 that the armhf leg of jammy takes with qemu, where the configure scripts are emulated and ccache does not help. The same files every time. One script, `bin/install_static_deps.sh`, has the versions and the checksums, and every build runs it: it installs them in a folder (`static-deps`, as `DESTDIR`, the argument of the script or `STATIC_DEPS_DIR`) and copies it to `/usr/local`, and `actions/cache` keeps the folder: on a hit the script only copies it. On Linux (the build and the packages) it builds expat and unbound with the flags of the hardening and no `-g`, through ccache when it is there, so the Linux build restores its ccache first; on macOS it builds unbound only, against the expat and the openssl@3 of brew. Measured in a clean Ubuntu 24.04 container, one job: 118 s to build both and 0.1 s to copy them again, 3 MB.

- The key has what the files depend on: the script (which has the versions, the checksums and the options of configure) and, on Linux, `bin/hardening_flags.sh`, which it sources, the runner or container (`ubuntu-24.04` is written in the key of Linux, change it with the `runs-on`; `matrix.os` on macOS; the release and architecture for the packages) and, on macOS, the versions of the openssl@3 and the expat of brew that unbound is linked against.
- An entry is never replaced, a new key is a new entry, so pull requests save them too, unlike ccache: they are 3 MB on Linux (the size on macOS is not measured), the old ones are not read again and the cleanup of a closed pull request deletes the ones of its own. A release restores the ones of main, as it does with ccache.

### The module with -O1 and without LTO in the packages

The deb and rpm builds set `BINDINGS_O1=ON` (the option of `CMakeLists.txt` that compiles the module with `-O1`) for everything that is not a tag, and `OFF` for a tag. The packages of main and of the pull requests are snapshots, with `~git<commit>` in their version, and a release is built again for the tag. What follows for ccache: the objects of the module are not the same with `-O1` and with `-O3`, so the release does not find in the cache of main the ones of the module, and compiles it again. The rest of the build (monero, monero-cpp) hits as before. Link-time optimization goes the same way: the builds set `ENABLE_LTO=OFF` (the option of `CMakeLists.txt`, which the module has on by default) for everything that is not a tag, and `ON` for a tag, and the objects of the module are not the same with LTO either. The wheels of macOS and Windows are built with `-O3` in main as well, without LTO, and the release builds them again for the tag, with it.

### Quota

GitHub gives 10 GB per repo, least recently used goes first, and anything not touched for 7 days is dropped.

On 2026-12-09 the repo held about 7 GB: 4.2 GB for the ccache of the deb builds (12 entries of 255 to 430 MB, one for each leg of before resolute), 2 GB of MSYS2 packages (16 entries), 0.9 GB of setup-python (9) and 0.2 GB for the other ccache entries (Linux tests 58 MB, `macos-15` 85 MB, Windows 42 MB). With the entries of resolute and of the other macOS runners it should be near 8.5 GB (estimate).

The deb entries are the large ones, and still under the 500M of `CCACHE_MAXSIZE`. Each name has one entry. When an entry is evicted the job starts cold, a Windows run did exactly that.

The rpm builds add six entries (Fedora 45 and 44, Enterprise Linux 10, each on amd64 and arm64), capped at 500M each like the deb ones: up to 3 GB more, which with the estimate above is over the 10 GB (estimate, not measured). After the first run of the rpm builds on `main`, `gh cache list` shows what they take, and `CCACHE_MAXSIZE` in `build-packages.yml` is what to lower if the older entries start to be evicted, or the legs that can be dropped from main (the armhf deb ones, or the rpm of the oldest release).

The caches that a pull request makes (`refs/pull/<number>/merge`) are read by that pull request only, so they are of no use once it is closed. The MSYS2 and pip ones pile up: their keys have a hash of the packages and of the requirements, and each change makes a new entry. `cleanup-caches.yml` deletes them when the pull request is closed or merged. The caches of `main` are not touched, every pull request reads them. To do it by hand, `gh cache list --ref refs/pull/<number>/merge`, then `gh cache delete <id>`.

### What it buys

Measured on `build monero` for Windows: about 9 minutes with a cold cache, about 1 minute with a warm one (184 of 184 hits).

### Checking it works

Run `ci.yml` twice on the same branch with `workflow_dispatch`. Second run should show mostly hits in the "Show ccache statistics" step (for deb it's the end of the build step, printed by `debian/rules`). Stats are zeroed at the start of each job, so they're only for that run.

To start over: `gh cache list`, then `gh cache delete <id>`.
