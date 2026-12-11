## Breaking changes

<!-- the ones of this release, since the one before: replace them for the next one, or remove the section -->

- **`verify_message()` raises the errors that say nothing about the signature**, as `MoneroError`: a closed wallet, a server that can not be reached, a wallet that does not support it. It returned a result that was not good for any error, and still does for a signature or an address that are not valid.
- **`MoneroWallet.get_attribute()` returns `None` for a key that the wallet does not have**, instead of an empty string, which is the value of an attribute set to it. An override of it in a subclass takes the key only and returns the value or `None`.
- **`MoneroWallet.get_transfers()` takes `account_idx` and `subaddress_idx`**, the names of the stubs and of the other methods, instead of `account_index` and `subaddress_index`.
- **`set_daemon_connection()` takes `proxy_uri`**, the name of the stubs, instead of `proxy`.
- **The macOS wheels are for Python 3.14**, on Apple silicon too, where the wheel of 0.9.13 was for Python 3.15.
- **There is no wheel for Macs with an Intel processor**: Homebrew makes no bottles for them any more, and GitHub retires its Intel runners in 2027. [Build the module from source](https://libmonero.github.io/monero-python/getting_started/build_linux_macos/) there.
- **Type annotations:** `get_listeners()` of a wallet and of a daemon returns a `set`, `MoneroWallet.get_attribute()` can return `None`, and `merge()` of `MoneroBlock`, `MoneroTxWallet`, `MoneroOutputWallet` and of the transfers takes its own class only, as the module does: a type checker can report new errors.

## Which file to download

| Platform | File |
| --- | --- |
| Debian (`bookworm`, `trixie`) and Ubuntu (`jammy`, `noble`, `resolute`) on `amd64`, `arm64`, `armhf` | `python3-monero_<version>-1<distro>1_<arch>.deb`, installed with `sudo apt install ./<file>` |
| Fedora (`fc45`, `fc44`) and Enterprise Linux 10 (`el10`: RHEL, AlmaLinux, Rocky Linux) on `x86_64`, `aarch64` | `python3-monero-<version>-1.<dist>.<arch>.rpm`, installed with `sudo dnf install ./<file>`, after `dnf install epel-release` on Enterprise Linux |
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

