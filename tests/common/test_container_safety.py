from __future__ import annotations

import os
import subprocess
import sys
import textwrap

from typing import Any

import pytest
import monero
from monero import (
    IncomingTransferComparator, MoneroAddAuxiliaryPowResult, MoneroAuxiliaryPow, MoneroConnectionSpan, MoneroDaemonSyncInfo,
    MoneroIncomingTransfer, MoneroKeyImage, MoneroKeyImageExportResult, MoneroOutputWallet, MoneroPeer, OutputComparator
)
from utils import BaseTestClass


def _run(code: str) -> subprocess.CompletedProcess[str]:
    """Run the code in a process of its own: what these tests guard against is the end of the process, which would end the tests too."""
    env: dict[str, str] = {**os.environ, "PYTHONPATH": os.pathsep.join(path for path in sys.path if path)}
    return subprocess.run([sys.executable, "-c", textwrap.dedent(code)], capture_output=True, text=True, check=False, env=env, timeout=120)


def _ok(code: str) -> str:
    """The output of the code, which has to end normally."""
    result: subprocess.CompletedProcess[str] = _run(code)
    assert result.returncode == 0, f"the process ended with {result.returncode}: {result.stderr[-400:]}"
    return result.stdout.strip()


@pytest.mark.unit
class TestContainerSafety(BaseTestClass):
    """A vector that changes while python uses it, and the sorts and the comparators, must not end the process.

    The vectors of the module are the ones of pybind11, which iterate with iterators of C++: a vector that is emptied or that grows
    while a loop runs left the loop with an iterator that pointed to freed memory.
    """

    #region Iteration

    # Can empty a vector in the loop that iterates it: the loop ends, as the one of a list does
    def test_iterate_while_the_vector_is_cleared(self) -> None:
        out: str = _ok("""
            from monero import MoneroBlock, MoneroTxWallet
            block = MoneroBlock()
            block.txs = [MoneroTxWallet() for _ in range(5)]
            txs = block.txs
            seen = 0
            for tx in txs:
                seen += 1
                txs.clear()
            print(seen)
        """)
        assert out == "1"

    # Can replace the list of a property in the loop that iterates it
    def test_iterate_while_the_property_is_replaced(self) -> None:
        out: str = _ok("""
            from monero import MoneroBlock, MoneroTxWallet
            block = MoneroBlock()
            block.txs = [MoneroTxWallet() for _ in range(5)]
            seen = 0
            for tx in block.txs:
                seen += 1
                block.txs = []
            print(seen)
        """)
        assert out == "1"

    # Can add to a vector in the loop that iterates it, and see the same elements as the loop of a list does
    @pytest.mark.parametrize("operation", ["append", "pop", "clear"])
    def test_iterate_like_a_list(self, operation: str) -> None:
        out: str = _ok(f"""
            from monero import VectorUint64
            def loop(items):
                seen = []
                for item in items:
                    seen.append(item)
                    if len(seen) < 6:
                        if "{operation}" == "append": items.append(100 + len(seen))
                        elif "{operation}" == "pop": items.pop()
                        else: items.clear()
                return seen
            print(loop(VectorUint64(range(4))) == loop(list(range(4))))
        """)
        assert out == "True"

    # Can still iterate a vector, and every vector gives back what it holds
    def test_iterate(self) -> None:
        vector_string: Any = getattr(monero, "VectorString")  # the vectors of the module have no stub
        vector: Any = vector_string(["a", "b", "c"])
        assert list(vector) == ["a", "b", "c"]
        assert [item for item in vector] == ["a", "b", "c"]
        iterator: Any = iter(vector)
        assert next(iterator) == "a"
        assert list(iterator) == ["b", "c"]
        assert list(vector_string()) == []

    # Can extend a vector with itself, as a list does
    @pytest.mark.parametrize("vector_type, items", [
        ("VectorString", '["a" * 40, "b" * 40, "c" * 40] * 300'),
        ("VectorInt", "list(range(-500, 500))"),
        ("VectorUint8", "list(range(200)) * 5"),
        ("VectorUint32", "list(range(1000))"),
        ("VectorUint64", "list(range(1000))")
    ])
    def test_extend_with_itself(self, vector_type: str, items: str) -> None:
        out: str = _ok(f"""
            import monero
            items = {items}
            vector = monero.{vector_type}(items)
            vector.extend(vector)
            first = list(vector) == items + items
            vector.extend(items[:3])
            print(first, list(vector) == items + items + items[:3])
        """)
        assert out == "True True"

    #endregion

    #region Equality while the vector changes

    # Can look for an object whose __eq__ changes the vector: it does not end the process
    @pytest.mark.parametrize("operation", ["x in vector", "vector.count(x)", "vector.index(x)", "vector.remove(x)"])
    def test_compare_with_an_object_that_changes_the_vector(self, operation: str) -> None:
        result: subprocess.CompletedProcess[str] = _run(f"""
            from monero import MoneroTxWallet, VectorMoneroTxWallet
            vector = VectorMoneroTxWallet([MoneroTxWallet() for _ in range(2000)])
            class Changes:
                calls = 0
                def __eq__(self, other):
                    Changes.calls += 1
                    if Changes.calls == 3: vector.clear()
                    return False
                __hash__ = None
            x = Changes()
            try:
                {operation}
            except ValueError:
                pass
            print("survived")
        """)
        assert result.returncode == 0, f"the process ended with {result.returncode}"
        assert result.stdout.strip() == "survived"

    #endregion

    #region Sorting

    # Can sort txs of different blocks at the same height: the comparator of monero-cpp says that each one is less than the other
    def test_sort_txs_of_different_blocks_at_the_same_height(self) -> None:
        out: str = _ok("""
            from monero import MoneroBlock, MoneroTxWallet, VectorMoneroTxWallet
            txs = []
            for i in range(300):
                block = MoneroBlock(); block.height = 100
                tx = MoneroTxWallet(); tx.hash = f"{i:064x}"
                block.txs = [tx]; tx.block = block
                txs.append(tx)
            vector = VectorMoneroTxWallet(txs)
            vector.sort()
            print([tx.hash for tx in vector] == [tx.hash for tx in txs])
        """)
        assert out == "True"

    # Can sort txs by height, the ones of a block in the order of the block, and the unconfirmed ones last, in their own order
    def test_sort_txs_by_height_and_block(self) -> None:
        out: str = _ok("""
            from monero import MoneroBlock, MoneroTxWallet, MoneroTx, VectorMoneroTxWallet, VectorMoneroTx
            def tx(name, block=None):
                t = MoneroTxWallet(); t.hash = name
                if block is not None: t.block = block
                return t
            b5, b2, b2b = MoneroBlock(), MoneroBlock(), MoneroBlock()
            b5.height, b2.height, b2b.height = 5, 2, 2
            a1, a2, c1, d1, d2, u1, u2 = tx("a1", b5), tx("a2", b5), tx("c1", b2), tx("d1", b2b), tx("d2", b2b), tx("u1"), tx("u2")
            b5.txs = [a1, a2]; b2.txs = [c1]; b2b.txs = [d1, d2]
            vector = VectorMoneroTxWallet([u1, a2, d2, a1, c1, u2, d1])
            vector.sort()
            print([t.hash for t in vector])
            wide = VectorMoneroTx([u2, c1, u1])
            wide.sort()
            print([t.hash for t in wide])
        """)
        # height 2 first: its two blocks in the order that the vector meets them (the one of d2 before the one of c1), each in the order of its own
        # block (d1 before d2, though d2 is first in the vector), then a1 and a2 (height 5, a2 first in the vector) and the unconfirmed ones as they were
        assert out.splitlines() == ["['d1', 'd2', 'c1', 'a1', 'a2', 'u1', 'u2']", "['c1', 'u2', 'u1']"]

    # Can sort incoming transfers by the height of their tx, and then by account and subaddress
    def test_sort_incoming_transfers(self) -> None:
        out: str = _ok("""
            from monero import MoneroBlock, MoneroTxWallet, MoneroIncomingTransfer, VectorMoneroIncomingTransfer
            def transfer(height, account, subaddress):
                block = MoneroBlock(); block.height = height
                tx = MoneroTxWallet(); tx.block = block; block.txs = [tx]
                t = MoneroIncomingTransfer(); t.tx = tx; t.account_index = account; t.subaddress_index = subaddress
                return t
            items = [transfer(3, 1, 0), transfer(2, 5, 5), transfer(3, 0, 9), transfer(3, 0, 1), transfer(1, 9, 9)]
            vector = VectorMoneroIncomingTransfer(items)
            vector.sort()
            print([(t.tx.block.height, t.account_index, t.subaddress_index) for t in vector])
        """)
        assert out.startswith("[(1, 9, 9), (2, 5, 5)")
        assert out.count("(3,") == 3

    #endregion

    #region Comparators

    # Can refuse to compare transfers and outputs that have no tx, or no index, instead of ending the process
    @pytest.mark.parametrize("call", [
        "IncomingTransferComparator.compare(MoneroIncomingTransfer(), MoneroIncomingTransfer())",
        "OutputComparator.compare(MoneroOutputWallet(), MoneroOutputWallet())",
        "MoneroIncomingTransfer() < MoneroIncomingTransfer()",
        "MoneroOutputWallet() < MoneroOutputWallet()",
        "VectorMoneroIncomingTransfer([MoneroIncomingTransfer(), MoneroIncomingTransfer()]).sort()"
    ])
    def test_compare_without_tx(self, call: str) -> None:
        out: str = _ok(f"""
            from monero import *
            try:
                {call}
                print("no error")
            except MoneroError as e:
                print("MoneroError")
        """)
        assert out == "MoneroError"

    # Can refuse to compare outputs that have a tx and no key image
    def test_compare_output_without_key_image(self) -> None:
        out: str = _ok("""
            from monero import *
            def output():
                tx = MoneroTxWallet(); o = MoneroOutputWallet(); o.tx = tx
                o.account_index = 0; o.subaddress_index = 0; o.index = 0
                return o
            try:
                OutputComparator.compare(output(), output())
                print("no error")
            except MoneroError:
                print("MoneroError")
        """)
        assert out == "MoneroError"

    # Can still compare them when they have what is compared
    def test_compare_complete_transfers(self) -> None:
        from monero import MoneroBlock, MoneroTxWallet
        first: MoneroIncomingTransfer = MoneroIncomingTransfer()
        second: MoneroIncomingTransfer = MoneroIncomingTransfer()
        for transfer, height, account in ((first, 1, 0), (second, 2, 0)):
            block: MoneroBlock = MoneroBlock()
            block.height = height
            tx: MoneroTxWallet = MoneroTxWallet()
            tx.block = block
            block.txs = [tx]
            transfer.tx = tx
            transfer.account_index = account
            transfer.subaddress_index = 0
        assert IncomingTransferComparator.compare(first, second)
        assert not IncomingTransferComparator.compare(second, first)
        assert first < second
        assert not second < first
        # an output is compared by the key image only when everything before it is equal, so it is not asked for before
        outputs: list[MoneroOutputWallet] = []
        for height, image in ((1, "b"), (1, "a"), (2, None)):
            block = MoneroBlock()
            block.height = height
            tx = MoneroTxWallet()
            tx.block = block
            block.txs = [tx]
            out: MoneroOutputWallet = MoneroOutputWallet()
            out.tx = tx
            out.account_index = 0
            out.subaddress_index = 0
            out.index = 0
            if image is not None:
                key_image: MoneroKeyImage = MoneroKeyImage()
                key_image.hex = image
                out.key_image = key_image
            outputs.append(out)
        assert OutputComparator.compare(outputs[0], outputs[2])
        assert not OutputComparator.compare(outputs[2], outputs[0])
        assert outputs[0] < outputs[2]

    #endregion

    #region None in the lists of the properties

    # Can refuse None in the lists that are not one of the vectors of the module, wherever they come in: property and keyword
    @pytest.mark.parametrize("cls, field, element", [
        (MoneroDaemonSyncInfo, "peers", MoneroPeer),
        (MoneroDaemonSyncInfo, "spans", MoneroConnectionSpan),
        (MoneroKeyImageExportResult, "key_images", MoneroKeyImage),
        (MoneroAddAuxiliaryPowResult, "aux_pow", MoneroAuxiliaryPow)
    ], ids=["peers", "spans", "key_images", "aux_pow"])
    def test_list_property_with_none(self, cls: type, field: str, element: type) -> None:
        obj: Any = cls()
        with pytest.raises(TypeError):
            setattr(obj, field, [None])
        with pytest.raises(TypeError):
            setattr(obj, field, [element(), None])
        with pytest.raises(TypeError):
            cls(**{field: [None]})
        assert not getattr(obj, field)
        setattr(obj, field, [element()])
        assert len(getattr(obj, field)) == 1
        obj.serialize()
        repr(obj)
        assert obj == obj.copy() if hasattr(obj, "copy") else True

    #endregion
