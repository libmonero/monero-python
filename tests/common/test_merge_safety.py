from __future__ import annotations

import textwrap

import pytest
from utils import BaseTestClass, ChildProcess


@pytest.mark.unit
class TestMergeSafety(BaseTestClass):
    """merge() of objects that python built by hand must raise a MoneroError when it can not be done, and do what it did when it can.

    monero-cpp merges a graph of objects that are consistent with each other: it dereferences the tx of the outputs and of the transfers that
    it matches, the key images that it compares, and it casts what it merges to the class of the first one. Objects that lack any of them ended
    the process with a segmentation fault.
    """

    #region Merges that monero-cpp could not do

    # Can refuse to merge what has no key image to compare, a tx that has no back reference, and what is not of the same class
    @pytest.mark.parametrize("code", [
        pytest.param("""
            a = MoneroTx(); a.inputs = [MoneroOutput()]
            b = MoneroTx(); b.inputs = [MoneroOutput()]
            a.merge(b)
        """, id="inputs without key image"),
        pytest.param("""
            a = MoneroTxWallet(); a.inputs = [MoneroOutputWallet()]
            b = MoneroTxWallet(); b.inputs = [MoneroOutputWallet()]
            a.merge(b)
        """, id="wallet inputs without key image"),
        pytest.param("""
            t = MoneroTxWallet(); o = MoneroOutputWallet(); t.inputs = [o]; o.tx = t; t.outputs = [o]
            t.merge(t.copy())
        """, id="input and output of the same tx"),
        pytest.param("""
            a = MoneroTx(); mine = MoneroOutput(); mine.tx = a; a.outputs = [mine]
            b = MoneroTx(); theirs = MoneroOutput(); theirs.tx = b; theirs.key_image = MoneroKeyImage(); b.outputs = [theirs]
            a.merge(b)
        """, id="output without key image, merged with one that has it"),
        pytest.param("""
            a = MoneroTx(); b = MoneroTx()
            for tx in (a, b):
                output = MoneroOutput(); output.stealth_public_key = "s"; output.tx = tx; tx.outputs = [output]
            a.outputs[0].tx = None
            a.merge(b)
        """, id="matched output of another tx"),
        pytest.param("""
            a = MoneroOutput(); a.tx = MoneroTx()
            a.merge(MoneroOutput())
        """, id="output with a tx, merged with one that has none"),
        pytest.param("""
            b = MoneroOutput(); b.tx = MoneroTx()
            MoneroOutput().merge(b)
        """, id="output without a tx, merged with one that has it"),
        pytest.param("""
            a = MoneroOutputWallet(); a.tx = MoneroTxWallet()
            a.merge(MoneroOutputWallet())
        """, id="wallet output with a tx, merged with one that has none"),
        pytest.param("""
            a = MoneroIncomingTransfer(); a.tx = MoneroTxWallet()
            a.merge(MoneroIncomingTransfer())
        """, id="incoming transfer with a tx, merged with one that has none"),
        pytest.param("""
            a = MoneroTxWallet(); b = MoneroTxWallet()
            for tx in (a, b):
                transfer = MoneroIncomingTransfer(); transfer.account_index = 0; transfer.subaddress_index = 0; tx.incoming_transfers = [transfer]
            a.merge(b)
        """, id="incoming transfers of a tx that have no back reference"),
        pytest.param("""
            a = MoneroTxWallet(); b = MoneroTxWallet()
            a.outgoing_transfer = MoneroOutgoingTransfer(); b.outgoing_transfer = MoneroOutgoingTransfer()
            a.merge(b)
        """, id="outgoing transfers of a tx that have no back reference"),
        pytest.param("""
            MoneroTx.merge(MoneroTxWallet(), MoneroTx())
        """, id="a wallet tx merged with a tx that is not of a wallet"),
    ])
    def test_refuse_to_merge(self, code: str) -> None:
        body: str = textwrap.indent(textwrap.dedent(code).strip(), "    ")
        out: str = ChildProcess.ok(f"from monero import *\ntry:\n{body}\n    print('merged')\nexcept MoneroError:\n    print('MoneroError')\n")
        assert out == "MoneroError"

    #endregion

    #region Merges that monero-cpp can do

    # Can merge txs that have what monero-cpp needs: the outputs by stealth public key, the inputs by key image, and the txs of a block by hash
    def test_merge_consistent_txs(self) -> None:
        out: str = ChildProcess.ok("""
            from monero import *

            def tx(amount):
                t = MoneroTx(); t.hash = "h"
                i = MoneroOutput(); i.key_image = MoneroKeyImage(); i.key_image.hex = "k"; i.tx = t; t.inputs = [i]
                o = MoneroOutput(); o.stealth_public_key = "s%d" % amount; o.amount = amount; o.tx = t; t.outputs = [o]
                return t

            a, b = tx(1), tx(1)
            b.outputs[0].amount = 1
            a.merge(b)
            same = (len(a.inputs), len(a.outputs))
            a, b = tx(1), tx(2)
            a.merge(b)
            print(same, (len(a.inputs), len(a.outputs)), all(o.tx is a for o in list(a.outputs) + list(a.inputs)))
        """)
        assert out == "(1, 1) (1, 2) True"

    # Can merge an output that has a stealth public key with one that has none, as it did: they are not the same output
    def test_merge_outputs_with_and_without_stealth_public_key(self) -> None:
        out: str = ChildProcess.ok("""
            from monero import *

            def tx(stealth):
                t = MoneroTx(); t.hash = "h"
                o = MoneroOutput(); o.tx = t; t.outputs = [o]
                if stealth: o.stealth_public_key = "s"
                return t

            a = tx(False); a.merge(tx(True)); print(len(a.outputs))
            a = tx(True); a.merge(tx(False)); print(len(a.outputs))
        """)
        assert out.split() == ["2", "2"]

    # Can merge the wallet txs that have the same transfers, and a tx that has no block into one that has it
    def test_merge_consistent_wallet_txs(self) -> None:
        out: str = ChildProcess.ok("""
            from monero import *

            def tx(amount, block=None):
                t = MoneroTxWallet(); t.hash = "h"
                transfer = MoneroIncomingTransfer(); transfer.account_index = 0; transfer.subaddress_index = 1; transfer.amount = amount; transfer.tx = t
                t.incoming_transfers = [transfer]
                out = MoneroOutgoingTransfer(); out.tx = t; t.outgoing_transfer = out
                if block is not None:
                    block.txs = [t]; t.block = block
                return t

            a = tx(5); a.merge(tx(5)); print(len(a.incoming_transfers), a.incoming_transfers[0].amount)
            block = MoneroBlock(); block.height = 7
            a = tx(5); b = tx(5, block); a.merge(b); print(a.block is block, block.txs[0] is a)
            ba = MoneroBlock(); bb = MoneroBlock(); ba.height = 3; bb.height = 3
            ta = tx(5, ba); tb = tx(5, bb); ta.merge(tb); print(len(ta.incoming_transfers))
        """)
        assert out.split("\n") == ["1 5", "True True", "1"]

    # Can merge blocks that have the txs of each, and the outputs and transfers that have their tx
    def test_merge_consistent_blocks(self) -> None:
        out: str = ChildProcess.ok("""
            from monero import *

            def block(hashes):
                b = MoneroBlock(); b.height = 4; b.txs = []
                for h in hashes:
                    t = MoneroTx(); t.hash = h; t.block = b; b.txs.append(t)
                return b

            a = block(["x", "y"]); a.merge(block(["y", "z"])); print([t.hash for t in a.txs])
            o = MoneroOutputWallet(); t = MoneroTxWallet(); o.tx = t; t.outputs = [o]
            p = MoneroOutputWallet(); p.tx = t; p.amount = 3
            o.merge(p); print(o.amount)
            i = MoneroIncomingTransfer(); i.tx = t; j = MoneroIncomingTransfer(); j.tx = t; j.amount = 9
            i.merge(j); print(i.amount)
        """)
        assert out.split("\n") == ["['x', 'y', 'z']", "3", "9"]

    #endregion
