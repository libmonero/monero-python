# TODO

## Light wallet tests: the lookahead of the account of lws is a margin, not a guarantee

All the types of wallet use the same seed, and in CI the full and the rpc wallets run before the light one. The account of lws sees a tx to an account or to a
subaddress only if it is registered (`account_lookahead`, `subaddress_lookahead`, and what `create_account()` and `create_subaddress()` register). The txs that
the other types made to accounts or subaddresses outside of the lookahead are not seen by the light wallet, and the equality tests, which compare it with a
ground truth restored from the same `FIRST_RECEIVE_HEIGHT`, would fail on the number of txs.

`TestUtils.get_wallet_config_light()` registers 10 accounts and 30 subaddresses for each (the sends to multiple subaddresses go up to 5 accounts and 15
subaddresses; lws accepts 1000 subaddresses for an account), and restores from `FIRST_RECEIVE_HEIGHT`, as the other types do.

To do: a test that creates more accounts or subaddresses than the lookahead needs the lookahead raised, or the light wallet to register the accounts and
subaddresses of the other types (for instance with a bigger lookahead only for the account that the tests share).

## Light wallet: keep the payment id of the txs that it creates

`test_get_txs_with_payment_ids` is `xfail` for the light wallet. monero-lws decrypts the encrypted payment id with the view key of the account for every tx
of the account, also for the ones that it sent, and the result is random bytes, so `MoneroWalletLight` does not use the payment id that lws reports for an
outgoing tx (`monero_wallet_light.cpp`, `get_txs()`). The other wallets keep the id of the txs that they create (the one of the integrated address), and the
tests look for at least two txs with a payment id. The light wallet does not keep it.

To do: keep the payment id of the txs that the wallet creates (from the integrated address, or `config.payment_id`) in the cache, by the hash of the tx, and use
it for the outgoing txs instead of the one of lws.

## macOS: try the boost of Homebrew instead of boost 1.85

`bin/install_boost_macos.sh` installs `boost@1.85`, which Homebrew disabled on 2026-04-05, from a tap of its own. The formula depends on `icu4c@78`, which is
deprecated and will be disabled on 2027-10-30: the install of boost can break then. monero-project builds with boost 1.87 on Windows and with 1.90 on Ubuntu
26.04, a newer boost has not been tried on macOS.

To do: on a branch of its own, build the four macOS runners with the `boost` formula. Boost 1.85 is also why the build uses `openssl@3` and builds a static
unbound against it, so see whether those are still needed. If it works, remove the script.

## Windows: move from MINGW64 to UCRT64 or CLANG64

The CI warns that the MSYS2 environment of the Windows build is deprecated: `[msystem-mingw64] MINGW64 is deprecated. Migrate to UCRT64 or CLANG64`.
`bin/msys2_pins.txt` pins packages of the mingw64 repository, and some of them have already been dropped from it.

To do: build with UCRT64. The package names change to `mingw-w64-ucrt-x86_64-*`, so the pins have to be made again. Check the module, the hardening of the
wheel and the unit tests on it.

## RPM: Fedora 45 builds with OpenSSL 3 and without Trezor

The Fedora 45 package is built with `openssl3-devel`, which replaces `openssl-devel`: Fedora 45 has OpenSSL 4, and `contrib/epee/src/net_ssl.cpp` of
monero-project does not compile with it (`X509_get_subject_name()` returns a `const X509_NAME*`). The package depends on `openssl3-libs` for that.

Trezor is off on Fedora 45: the check of protobuf in `cmake/CheckTrezor.cmake` of monero-project compiles with `-DCMAKE_CXX_STANDARD=11`, and the
abseil of protobuf 6.33 needs C++17 (`#error "C++ versions less than C++17 are not supported."`), so `device_trezor` is a stub.

To do: when monero-project supports OpenSSL 4 and protobuf 6, build Fedora with `openssl-devel` again and take the `%if 0%{?fedora} >= 45` out of
`rpm/python3-monero.spec`, and the sentence about it from `docs/mkdocs/docs/en/getting_started/installation.md`.

## RPM: Enterprise Linux 9 and openSUSE

Enterprise Linux 9 is not built: its Python 3 is 3.9, and `requires-python` is `>=3.10` (it has `python3.12`, which the spec would have to use
instead of `%{python3}`). openSUSE (Leap, Tumbleweed) is not built either, it needs its own names of the packages in the spec.
