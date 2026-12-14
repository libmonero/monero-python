---
title: Troubleshooting
---
# Troubleshooting

What goes wrong most often, what it means, and what to do. The [log of monero](utils/logging.md) says more on what the wallet did.

## Installing and importing

| What happens | Why | What to do |
| --- | --- | --- |
| `pip`: *is not a supported wheel on this platform* | the wheel is built for another version of Python, the one of its name (`cp313` is 3.13) | install it with that Python, in a virtual environment of it ([Installation](../getting_started/installation.md#which-file)) |
| `import monero` imports another library | the `monero` package of PyPI is another project, with the same name | uninstall it from the environment ([Installation](../getting_started/installation.md#the-other-monero-package)) |
| `ModuleNotFoundError: No module named 'monero'` with a module built from source | the folder of the built module is not on the path | `pip install .`, or `PYTHONPATH` set to the folder with `monero.cpython-*.so` |

## Connecting

| What happens | Why | What to do |
| --- | --- | --- |
| `Network error: no response from http://.../json_rpc (timeout: 180000ms)` | the server is not at that address or port, or it does not answer in 3 minutes | check the URI and the port of the network ([Glossary](glossary.md#networks)); `timeout_ms` of the [connection](connection.md) waits less, or more |
| the connection is refused for its credentials | the server has `--rpc-login`, and the connection has another one, or none | the same `username` and `password` ([RPC Connection](connection.md)) |
| a call of the daemon is refused, the others work | a public node runs with `--restricted-rpc`, which refuses what administers the daemon | a daemon of your own ([Daemon Interface](daemon.md)) |

## Creating and opening wallets

| What happens | Why | What to do |
| --- | --- | --- |
| `Must provide wallet network type` | the config has no `network_type` | set it: mainnet, stagenet or testnet |
| `Network type must be mainnet when using regtest option` | a regtest wallet has the addresses of mainnet | `network_type = MAINNET` with `regtest = True` ([Developing on Regtest](../examples/scenarios/developing_on_regtest.md)) |
| `Wallet already exists: <path>` | there is a wallet at that path | open it, or choose another path |
| `Cannot specify restore height when creating random wallet` | a new wallet has no past to look in | no `restore_height`: it starts from the height of the daemon |
| `get_height() not supported`, and the like | the wallet type does not have that method | another wallet type ([Wallet Support](wallet_support.md)) |

## Balances and payments

| What happens | Why | What to do |
| --- | --- | --- |
| a restored wallet shows a balance of 0 | it is not synced yet, or its `restore_height` is after its payments | `sync()`; restore from an earlier height ([Backup and Recovery](../examples/scenarios/backup_and_recovery.md)) |
| a payment is seen, and the balance does not count it | it is in the pool: the balance counts a payment from its first block | wait for a block |
| the balance counts a payment, and it can not be spent | it is locked: 10 blocks after its block, or until its `unlock_time` | [When an output can be spent](glossary.md#when-an-output-can-be-spent) |
| a payment does not show at all | the wallet missed it, or it went to another network | [`scan_txs`][monero.MoneroWallet.scan_txs] with its hash |
| a transaction can not be created for the money | the unlocked balance of the account is less than the amount and the fee | wait for the locked outputs, or send less |

## Python

| What happens | Why | What to do |
| --- | --- | --- |
| the memory of a long-running application grows | the transactions, transfers and outputs that it got are never freed | [`MoneroUtils.free`][monero.MoneroUtils.free] once done with them ([Memory](architecture.md#memory)) |
| it still grows, with everything freed | the allocator of glibc keeps memory that the process freed | jemalloc as the allocator, with `LD_PRELOAD` ([Memory](architecture.md#memory)) |
| `output.tx` is `None` in an output that a listener kept | the wallet freed it after calling the listener | copy what is needed in the listener ([Listening to a Wallet](../examples/basics/listening_to_a_wallet.md)) |
| an exception raised in a listener is printed, and the caller does not get it | the wallet or the daemon calls the listener from its own thread, so the exception cannot go back to the code that started it: it goes to `sys.unraisablehook` | catch it in the listener, or set `sys.unraisablehook` to handle it |
| a listener is not called for what happens as the script ends | the library stops the listeners when the interpreter exits: the calls in progress have up to 5 seconds to return, and then the listeners are removed | wait for the notification before the script ends ([Architecture](architecture.md#listeners)) |
| `except MoneroError` does not catch an error | that call still raises a `RuntimeError` | `except RuntimeError` catches both ([Errors](errors.md)) |

## The process ends

A call that ends the process, with a segmentation fault or an abort, and not with an exception, has a defect of monero-cpp behind it, which
the library does not catch. The first three come up with objects that Python builds by hand or leaves incomplete, as a test does: the
objects that a wallet or a daemon returns are complete.

| What happens | Why | What to do |
| --- | --- | --- |
| `sort()` of a `VectorMoneroTx`, `VectorMoneroTxWallet` or `VectorMoneroIncomingTransfer`, `compare()` of a [comparator](utils/helpers.md#comparators), or `<` between two transfers or outputs ends the process | the comparators of monero-cpp read the `tx` of a transfer or of an output, and the `key_image` of an output, without looking if they are there, and transactions of different blocks at the same height are not in an order that `sort` can use | give the objects what they read, or sort in Python: `sorted(txs, key=lambda tx: (tx.get_height() is None, tx.get_height() or 0))` puts the unconfirmed last, and keeps the order of the transactions of one height |
| `merge()` ends the process | it reads what the objects have without looking if they have it: the `tx` of an output or of a transfer, and `is_confirmed` of a transaction (an abort in a build that checks the optionals) | merge objects that a wallet or a daemon returned; for objects built by hand, give them what the merge reads |
| the process ends as a long chain of objects is freed | the objects of the model hold each other with `shared_ptr`, and their destructors call each other: a chain of 60 000 objects overflowed the stack of 8 MB of Linux, one of 50 000 did not | not to build such a chain: a block, its transactions and their transfers and outputs are a few levels deep. [`MoneroUtils.free`][monero.MoneroUtils.free] breaks the links of a graph |
| the process ends as a node answers | a response of JSON nested some tens of thousands of levels deep overflows the stack of the parser | a node of your own, or `https` ([Security](security.md#what-a-server-and-a-string-can-do)) |
