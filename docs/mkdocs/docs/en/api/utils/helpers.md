---
title: Test Helpers
---
# Test Helpers

The helpers that the tests of the library use, which it exposes as well: [`GenUtils`][monero.GenUtils], with the reconciliation of the
fields that `merge` uses, and the comparators that sort transactions, transfers and outputs as the wallet does.

::: monero.GenUtils

## Comparators

!!! warning "Objects that are not complete"
    The comparators are the ones of monero-cpp, which read the transaction of a transfer or of an output and the key image of an output
    without looking if they are there, and which do not order the transactions of different blocks at the same height. With the objects
    of a wallet or of a daemon that does not come up. With objects that are built by hand, or left incomplete, they end the process:
    [Troubleshooting](../troubleshooting.md#the-process-ends).

::: monero.TxHeightComparator

::: monero.IncomingTransferComparator

::: monero.OutputComparator
