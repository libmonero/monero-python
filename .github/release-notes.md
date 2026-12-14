## Breaking changes

<!-- the ones of this release, since the one before: replace them for the next one, or remove the section -->

- **`verify_message()` raises the errors that say nothing about the signature**, as `MoneroError`: a closed wallet, a server that can not be reached, a wallet that does not support it, a name that was taken for an address and resolves with a DNSSEC that is not valid or to no Monero address. It returned a result that was not good for any error, and still does for a signature or an address that are not valid.
- **`MoneroWallet.get_attribute()` returns `None` for a key that the wallet does not have**, instead of an empty string, which is the value of an attribute set to it. An override of it in a subclass takes the key only and returns the value or `None`.
- **`MoneroWallet.get_transfers()` takes `account_idx` and `subaddress_idx`**, the names of the stubs and of the other methods, instead of `account_index` and `subaddress_index`.
- **`set_daemon_connection()` takes `proxy_uri`**, the name of the stubs, instead of `proxy`.
- **The macOS wheels are for Python 3.14**, on Apple silicon too, where the wheel of 0.9.13 was for Python 3.15.
- **There is no wheel for Macs with an Intel processor**: Homebrew makes no bottles for them any more, and GitHub retires its Intel runners in 2027. [Build the module from source](https://libmonero.github.io/monero-python/getting_started/build_linux_macos/) there.
- **`None` is a `TypeError` where a value is needed**: the other object of `merge()`, the config or the connection of a client, an element of a list of the model (`block.txs = [None]`, `append(None)`, `relay_txs([None])`). Most of these ended the process. `relay_txs([None])` raised a `RuntimeError`, which `except RuntimeError` does not catch now ([Errors](https://libmonero.github.io/monero-python/api/errors/)).
- **`timeout_ms` of a connection is `None` or from `0` to `2**32 - 1`**, as it is in the constructor. The setter cut a larger value to 32 bits, so `2**32` was `0`, a request that never times out, and `None`, the default of 3 minutes, was a `TypeError`. A value that does not fit is a `TypeError` now.
- **`send_json_request()`, `send_path_request()` and `send_binary_request()` refuse the parameters that JSON can not hold**, a `NaN`, an infinity or an integer that does not fit in 64 bits, with a `ValueError`, and send nothing. They sent the request without its parameters, or with the integer changed into a float.
- **`VectorKeyImagePtr` and `UInt64Map` are not in the module any more.** Every method of them ended the process. Python gets the key images as a `list` and the map as a `dict`.
- **Type annotations:** `get_listeners()` of a wallet and of a daemon returns a `set`, `MoneroWallet.get_attribute()` can return `None`, and `merge()` of `MoneroBlock`, `MoneroTxWallet`, `MoneroOutputWallet` and of the transfers takes its own class only, as the module does: a type checker can report new errors.

## Other changes in behavior

<!-- the ones of this release, since the one before: replace them for the next one, or remove the section -->

- **An exception raised in a listener is reported**, to `sys.unraisablehook`, which prints it. The wallet and the daemon call a listener from their own thread, so it can not go back to the code that started the call. It was only logged, at a level that is off by default. Catch it in the listener, or set `sys.unraisablehook`.
- **A listener that is removed is released**, by `remove_listener()` and `remove_listeners()`. It was kept for as long as its wallet or daemon lived.
- **The listeners and the pollers stop when the interpreter exits**: the calls in progress have up to 5 seconds to return, then the listeners are removed. A script that ended while a listener was called could abort with `FATAL: exception not rethrown`.
- **The `repr` of a connection hides the credentials of its uris** (`http://***@host`), not only its password, so that they do not end up in a log. `serialize()` keeps them.

## Known issues

<!-- the ones that are still open: remove the ones that a release fixed, and the section when none is left -->

These end the process instead of raising an exception, and they are defects of monero-cpp. They come up with objects that Python builds by hand or leaves incomplete, as a test does, and not with the ones that a wallet or a daemon returns. [Troubleshooting](https://libmonero.github.io/monero-python/api/troubleshooting/#the-process-ends) says what to do for each.

- **`sort()` of a list of transactions, and `<` between transfers or outputs**: transactions of different blocks at the same height, transfers without their transaction, outputs without a key image.
- **`merge()`**: an output or a transfer without its transaction, a transaction whose `is_confirmed` is not set (an abort where the optionals are checked).
- **A chain of tens of thousands of linked objects overflows the stack when it is freed.**
- **A node that answers with JSON nested tens of thousands of levels deep ends the application that asked it** ([Security](https://libmonero.github.io/monero-python/api/security/#what-a-server-and-a-string-can-do)).

## Which file to download

| Platform | File |
| --- | --- |
| Debian (`bookworm`, `trixie`) and Ubuntu (`jammy`, `noble`, `resolute`) on `amd64`, `arm64`, `armhf` | `python3-monero_<version>-1<distro>1_<arch>.deb`, installed with `sudo apt install ./<file>` |
| Fedora (`fc45`, `fc44`) and Enterprise Linux 10 (`el10`: RHEL, AlmaLinux, Rocky Linux) on `x86_64`, `aarch64` | `python3-monero-<version>-1.<dist>.<arch>.rpm`, installed with `sudo dnf install ./<file>`, after `dnf install epel-release` on Enterprise Linux |
| Linux (`x86_64`, `aarch64`) with glibc 2.35 or newer, for any distribution | `monero-<version>-<python>-manylinux_2_35_<arch>.whl`, for Python 3.10 to 3.14, installed with `pip install <file>`; it has the libraries that the module needs |
| macOS (Apple silicon) | `monero-<version>-<python>-macosx_26_0_*.whl` on macOS 26 and later, `macosx_15_0_*` on macOS 15 |
| Windows (x86_64) | `monero-<version>-<python>-win_amd64.whl` |
| Windows (32 bit, x86) | `monero-<version>-<python>-win32.whl`, for a 32 bit Python |
| Anything else | `monero-python-<version>.tar.gz`, the source with its submodules (the "Source code" archives of GitHub have none of them) |

`coverage_monero_cpp_html.zip` is the coverage report of the tests.

## Verify a download

```bash
sha256sum -c --ignore-missing SHA256SUMS
gh attestation verify <file> --repo libmonero/monero-python
```

The first checks the file against the list published with the release, the second that it was built by the release workflow of this repository.

