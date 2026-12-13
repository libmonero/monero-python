from __future__ import annotations

import os
import subprocess
import sys
import textwrap

from typing import Any

import pytest
import monero
from monero import (
    MoneroAddAuxiliaryPowResult, MoneroAuxiliaryPow, MoneroConnectionSpan, MoneroDaemonSyncInfo, MoneroKeyImage,
    MoneroKeyImageExportResult, MoneroPeer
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
    """A vector that changes while python uses it, and a None in a list of objects, must not end the process.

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
