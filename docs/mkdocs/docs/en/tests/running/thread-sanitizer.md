---
title: Thread Sanitizer
---
# Thread Sanitizer

[ThreadSanitizer](https://github.com/google/sanitizers/wiki/ThreadSanitizerCppManual) (TSan) watches a program while it runs and reports
the **data races** in it: two threads that touch the same memory with no lock or atomic between them, at least one of them writing. It also
reports lock orders that can deadlock, a mutex that is used after it is destroyed and threads that are never joined. A race does not fail a
test by itself: it corrupts something now and then, or never on your machine and every Tuesday on a slower one. TSan finds it on the first
run that has both threads in it, even when nothing went wrong, with the two stacks that did it.

It is not a coverage of anything: it finds the races of the code that the tests run, and only of the code it was built into.

## Why it is here

The module has threads of its own, which the Python tests do not show:

- A wallet that syncs runs a thread of monero-cpp (`monero_wallet_full::m_syncing_thread`) that reads and changes the state of the wallet
  while Python calls the wallet from its own thread: the balance, the daemon connection, the height, `stop_syncing()`. The flags and the
  mutexes that keep them apart are in `monero_wallet_full.h`.
- That thread calls **back into Python** (`on_new_block`, `on_output_received`, ...): the bindings take the GIL there
  (`py::gil_scoped_acquire` in `py_monero_wallet.h`), and let it go in most of the methods of the daemon and the
  wallets, which wait for the node (`py::call_guard<py::gil_scoped_release>`). A lock that is taken in one order here and in the other there is a deadlock that no test
  waits long enough to see.
- The daemon and the wallet of RPC have a poller (`m_poller_mutex`) that calls the listeners, which the user adds and removes while it runs.

## What it covers, and what it does not

TSan only sees the code that was built with it. The module, monero-cpp and **monero-project** (`wallet2`, epee, the cryptography) are,
in the build of VS Code and in `SANITIZE=thread`; CPython is not, and neither is any build of CI, because building monero-project with it is
a build of hours that CI would have to repeat. Without monero-project (`MONERO_PROJECT_VARIANT=release`, see below):

- a race between two threads of monero-cpp or of the bindings is seen, with both stacks;
- a race with an access that is inside `wallet2` is not seen, or is seen on one side only, which TSan does not report; with monero-project
  built with it, it is seen;
- the locks of CPython, the GIL included, are `pthread` calls that TSan catches, so it knows what the GIL orders: a module with threads
  that call back into Python, and a callback that takes the GIL, ran without a false report.

A report is a place to look at, not always a bug: a flag that is read without a lock on purpose, on a type that is not `std::atomic`, is
one too, and the fix may be to make it atomic.

## Building it

In VS Code, the **Build** button has **Module (thread sanitizer)**: `build: monero-python module (thread sanitizer)`. It builds monero-cpp
with the sanitizer first, in `build-tsan-monero-cpp/`, after monero-project with it, in `build/tsan/` of its folder (`external/monero-cpp/external/monero-project/`),
then the module in `build-tsan/`, linked with that one. They are folders of their own, so the other builds, the release of monero-project
among them, stay as they are. With one job it took 11 minutes for monero-cpp and 15 for the module, and one compile took up to 2.4 GB for
monero-cpp and 3.6 GB for the module: on a machine with 8 GB close what is not needed first. monero-project is the long one: hours, the first
time, with one job, and then ccache has its objects. Before it was the one of the release, and monero-cpp took the 11 minutes.

Without VS Code:

```bash
SANITIZE=thread ./bin/build_monero_cpp.sh
cmake -B build-tsan -DENABLE_TSAN=ON -DMONERO_CPP_BUILD="$PWD/build-tsan-monero-cpp" \
    -DMONERO_PROJECT_BUILD="$PWD/external/monero-cpp/external/monero-project/build/tsan" -Dpybind11_DIR="$(python3 -m pybind11 --cmakedir)"
cmake --build build-tsan
```

`MONERO_PROJECT_VARIANT=release SANITIZE=thread ./bin/build_monero_cpp.sh` builds only monero-cpp with the sanitizer, with the release of
monero-project, as before: the build of the module then has no `-DMONERO_PROJECT_BUILD`. `./bin/build_monero_cpp.sh monero-project` builds the
one and `monero-cpp` the other.

`ENABLE_TSAN` builds the module with `-O1 -g -fsanitize=thread` and no LTO, and monero-cpp is built with `-O2 -g` and the same flag. It does
not go with `ENABLE_COVERAGE`. It needs GCC's `libtsan`
(`libgcc-*-dev` on Debian and Ubuntu).

## Running the tests

Python is not built with the sanitizer, so the module does not load as it is: the runtime of the sanitizer has to be loaded before Python
does. `bin/pytest_tsan.sh` does that, and what else it needs, and then runs pytest with what you give it:

```bash
./bin/pytest_tsan.sh -m unit --ignore=tests/common/test_malicious_server.py
./bin/pytest_tsan.sh -m integration tests/wallet      # needs the network of docker, see Setup
```

In VS Code: `tests: unit (thread sanitizer)` and `tests: integration (thread sanitizer)`.

`tests/common/test_malicious_server.py` is left out of the unit tests: it limits the address space of the process it starts (`RLIMIT_AS`), and
the sanitizer, which maps a large shadow memory, does not run under a limit. Those 4 tests fail with `exit code 66` and, in the log of the
sanitizer, `ERROR: ThreadSanitizer: failed to allocate`: an error of the sanitizer, not a race.

What the script does for you:

- `LD_PRELOAD` of `libtsan` for Python only, not for the shell, so the tools that the tests start are not run under it;
- `setarch -R`, which turns off the randomization of the addresses for the process. The `libtsan` of GCC 13 on a recent kernel stops with
  `FATAL: ThreadSanitizer: unexpected memory mapping` otherwise;
- the reports go to `test_logs/tsan.<pid>`, because pytest keeps what a test that passes prints and TSan writes where it does not look;
- at the end it counts the reports, and the exit code is not 0 if there is one, even when every test passed; the errors of the sanitizer
  itself, as the one above, are counted apart.

`TSAN_OPTIONS` is added to what the script sets, for the options of the sanitizer: `TSAN_OPTIONS=halt_on_error=1 ./bin/pytest_tsan.sh ...`
stops at the first race, and `suppressions=<file>` hides the ones that are known.

## Reading a report

A race, shortened:

```text
WARNING: ThreadSanitizer: data race (pid=341674)
  Write of size 4 at 0x7ffff5571a4c by thread T2:
    #0 operator() toy.cpp:16 ...
  Previous write of size 4 at 0x7ffff5571a4c by thread T1:
    #0 operator() toy.cpp:15 ...
  Thread T2 (tid=341677, running) created by main thread at:
    #0 pthread_create ...
SUMMARY: ThreadSanitizer: data race toy.cpp:16 in operator()
```

The two accesses are the two stacks, the last part says where each thread was started, and `SUMMARY` is the line to search for. The same
race is reported once for a run. A frame that has no file is code that was not built with the sanitizer, which is where an access that
TSan did not see may be.

## Costs

The program runs 5 to 15 times slower and takes 5 to 10 times more memory, so the integration tests that wait for blocks take much longer,
and a test with a time limit of its own may fail for that and not for a race. It is for when you work on the threads, or look for a hang or
an intermittent failure, not for every run. CI does not run it.
