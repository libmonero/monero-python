---
title: Security
---
# Security

What an application that holds or receives Monero has to take care of: the keys, the servers it talks to, what its network shows, what
it gives away, and what it accepts as paid.

## The seed and the keys

The seed is the wallet: whoever has the 25 words has the money, on any machine, now and later. The keys are made from it.

- **Keep the seed offline**: on paper, not in a file, a database, a log, an environment variable or a message. Code that prints
  `get_seed()` to see that it works writes it to wherever its output goes.
- A **`seed_offset`** is a passphrase added to the seed: the same words with another offset are another wallet. It protects a seed that
  is found, if the offset is kept elsewhere.
- **The spend key spends**, the view key only sees. A machine that must stay online, a shop, a server, holds a
  [view-only wallet](glossary.md#keys-and-addresses), and the spend key stays on one that is not
  ([Signing Offline with a Cold Wallet](../examples/scenarios/cold_signing.md)).
- Funds that no single person should move are a [multisig wallet](../examples/basics/multisig.md): no participant alone has the
  money.

## The files of a wallet

A full wallet writes `<path>.keys`, its keys, encrypted with its password, and `<path>`, its cache, encrypted with a key made from the
keys: neither is read without the password. A weak password is guessed by whoever copies the files, so the files are kept as a secret too, and the password is not written next to them.
[`change_password`][monero.MoneroWallet.change_password] changes it; the seed does not change.

A wallet in memory, without a `path`, writes no file: what [`get_keys_file_buffer`][monero.MoneroWalletFull.get_keys_file_buffer] gives
is the same secret, wherever the application puts it.

## The RPC servers

A `monerod` or a `monero-wallet-rpc` answers whoever reaches its port, and a wallet server spends for them:

| Setting | What it does |
| --- | --- |
| `--rpc-bind-ip` | the address that the server listens on: `127.0.0.1` by default, the machine alone. Another address needs `--confirm-external-bind`, and exposes the server to that network |
| `--rpc-login user:password` | the credentials that a request needs. A wallet server without them, with `--disable-rpc-login`, spends for anyone that reaches it |
| `--rpc-ssl` and its certificates | TLS on the RPC: the credentials and the answers do not travel in clear. The connection checks the certificate unless `ssl_verify` is off ([RPC Connection](connection.md)), if its uri is written `https://` in lowercase: see [What a server and a string can do](#what-a-server-and-a-string-can-do) |
| `--restricted-rpc` | a daemon that answers what reads the chain and refuses what administers it: the one to expose, if one is exposed |

A wallet server stays on the machine of the application, or behind a network that only the application reaches. The connection of a
wallet server to its daemon has its own TLS, the [`SslOptions`][monero.SslOptions] of
[`MoneroWalletRpc.set_daemon_connection`][monero.MoneroWalletRpc.set_daemon_connection].
!!! warning "Not checked"
    `monero-wallet-rpc` is told to use TLS to its daemon as `autodetect` unless the connection has a certificate authority or fingerprints: in the
    code of monero-cpp it tries TLS, and it is not known to stop if the handshake fails. Until it is checked with a real server and a proxy that
    refuses the handshake, an `https://` daemon that was given no `SslOptions` is not a guarantee that the wallet server speaks TLS to it. Give
    the `SslOptions` with the certificate of the daemon, or keep the wallet server and its daemon in a network of their own.

## The daemon, and what it learns

A wallet asks a daemon for the blocks and the transactions, and sends its own through it. The daemon learns from the requests:

- the **IP address** of the wallet, and when it is online;
- the **transactions that it sends**, from that IP address, at the moment they are sent;
- part of what it looks for, from the outputs that a transaction asks for.

A daemon of your own learns nothing that you do not know. A remote node, of somebody else, learns the above: enough to link the
transactions sent from one IP address. The [`proxy_uri`](connection.md) of the connection sends the requests through Tor:

```python
from monero import MoneroRpcConnection

connection = MoneroRpcConnection("http://<onion address>.onion:18081")
connection.proxy_uri = "127.0.0.1:9050"     # the SOCKS of Tor
```

A wallet treats its daemon as **trusted** or not (`is_trusted_daemon` of the [config](data_model/wallet/inputs.md)): with an untrusted
one it refuses what would show the daemon which outputs are its own, such as
[`rescan_spent`][monero.MoneroWallet.rescan_spent]. Only a daemon of your own is trusted.

## What a server and a string can do

The library does not limit what it reads from a server, nor what it does with a string that it is given where it expects an address:

- **A node answers what it wants.** A response of JSON nested some tens of thousands of levels deep ends the process (a stack overflow in the
  parser of monero-cpp, not an exception), and a response of a few MB can use some hundreds of times its size in memory. A remote node, or
  whoever is in the path to one over plain `http`, can stop an application that asks it. A node of your own, or one that is trusted, is not
  this risk, and `https` shuts out the path (the tests of the repository against a malicious server mark the two as known failures until
  monero-cpp limits them).
- **`https` is written in lowercase.** The scheme is compared as it is written: `HTTPS://host` is not taken as TLS, and the connection goes in
  clear, with `ssl_verify` on, and without a word. Uris that come from a file or from a user are normalized first.
- **A string that is not an address can be a name to look up.** Where a method expects an address (`verify_message` is one), a string that is
  not one is looked up by DNS as an [OpenAlias](https://openalias.org/){ target="_blank" rel="noopener" }, even by a
  [`MoneroWalletKeys`][monero.MoneroWalletKeys], which does not need a server for anything else. An application that passes what a user typed
  sends that name to its resolver. [`MoneroUtils.is_valid_address`][monero.MoneroUtils.is_valid_address] says first if it is an address.
  `verify_message` raises a `MoneroError` when the name resolves with a DNSSEC that is not valid, or to no Monero address: that says nothing
  about the signature. A string that is not an address and does not resolve gives a result that is not good, as it does with a wallet server.
- **A chain of objects that is tens of thousands of links long ends the process when it is freed.** The objects of the model hold each other
  with `shared_ptr`, which free what they hold one after the other, in the stack: a chain of some tens of thousands of objects, each the tx
  of the output of the one before, overflows the stack of a thread of 8 MB when the first of them goes (a segmentation fault, not an
  exception). The graph of a response of a node has a few levels, so a node does not make one: only code that builds the chain does.
- **What an application drops is not freed.** The graph of a block, its transactions and their transfers refer to each other, and Python
  does not free it: [`MoneroUtils.free`][monero.MoneroUtils.free] does ([Memory](architecture.md#memory)).

## What each proof gives away

| Given | Shows to whoever gets it |
| --- | --- |
| the private view key | every payment received by the wallet, with its amount, from now and from the past; with the key images, also what it spends |
| the key of a transaction, [`get_tx_key`][monero.MoneroWallet.get_tx_key] | that the transaction paid an address, and how much: to anyone, for good |
| a transaction proof, [`get_tx_proof`][monero.MoneroWallet.get_tx_proof] | the same, for its message only ([Proving a Payment in a Dispute](../examples/scenarios/payment_dispute.md)) |
| a reserve proof | the outputs that hold the amount, and their key images: when they are spent, from then on ([Proof of Reserves](../examples/scenarios/proof_of_reserves.md)) |
| a signed message | that the signer has the keys of the address, for that message |

## What counts as paid

A payment seen is not a payment that can be spent:

- **In the pool** it can still be replaced by a double spend: a payment counts once it has the confirmations that its amount deserves.
- **An `unlock_time`** can lock it for centuries, with all its confirmations: a payment counts only with an `unlock_time` of `0`
  ([When an output can be spent](glossary.md#when-an-output-can-be-spent)).
- **The address** that it went to is the one of the order, of the right network: a subaddress for each order tells them apart
  ([Accepting Payments in a Shop](../examples/scenarios/accepting_payments.md)).

## The logs

The log of monero writes hashes of transactions and amounts, and more at the higher [levels](utils/logging.md): a log is kept as
private as the wallet, and the level of production is the lowest that serves.

## The library

The packages of a release are attested by the workflow that built them, and listed in its `SHA256SUMS`: a download is checked before it
is installed ([Installation](../getting_started/installation.md#checking-the-download)). A vulnerability of the library is reported
privately, as [Contributing](../contributing/index.md) says.
