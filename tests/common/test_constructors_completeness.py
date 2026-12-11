"""Every data class of the module has a constructor that takes its attributes, also the ones that are added later."""
import logging
import re
from typing import Any, Callable, cast

import monero
import pytest
from monero import (
    MoneroAccountTag, MoneroAddressBookEntry, MoneroAuxiliaryPow, MoneroDecodedAddress, MoneroDestination, MoneroError,
    MoneroOutputQuery, MoneroRpcConnection, MoneroSyncResult, MoneroTransferQuery, MoneroTxQuery, SerializableStruct
)

from utils import BaseTestClass

logger: logging.Logger = logging.getLogger("TestConstructorsCompleteness")

# the classes whose constructors take the arguments that make one, which is not made of any of its attributes
POSITIONAL: tuple[type, ...] = (
    MoneroAccountTag, MoneroAddressBookEntry, MoneroAuxiliaryPow, MoneroDecodedAddress, MoneroDestination, MoneroRpcConnection,
    MoneroSyncResult
)
# the attributes that refer to the object that contains a struct, which sets them
PARENTS: set[str] = {"tx", "block", "tx_set"}


def _data_classes() -> list[type]:
    values: list[Any] = list(vars(monero).values())
    classes: list[type] = [v for v in values if isinstance(v, type) and issubclass(v, SerializableStruct) and v is not SerializableStruct]
    return sorted((c for c in classes if c not in POSITIONAL), key=lambda c: c.__name__)


def _attributes(cls: type) -> set[str]:
    names: set[str] = set()
    for base in cls.__mro__:
        for name, member in vars(base).items():
            if isinstance(member, property) and member.fset is not None:
                names.add(name)
    return names - PARENTS


def _keywords(cls: type) -> dict[str, str]:
    """The keywords of the constructor and their types, from the signature that pybind11 writes in its docstring."""
    doc: str = str(cls.__init__.__doc__)
    keywords: dict[str, str] = dict(re.findall(r"(\w+): Optional\[(.*?)\] = None(?=, |\))", doc))
    # the config that a config copies is not an attribute
    keywords.pop("config", None)
    return keywords


def _sample(type_name: str) -> Any:
    """A value of a type of a signature, other than the one of an empty struct."""
    name: str = type_name.removeprefix("monero.")
    simple: dict[str, Any] = {"int": 1, "str": "a", "bool": True, "float": 1.5}
    # pybind11 3 writes the numbers that it accepts as typing.SupportsInt and typing.SupportsFloat, and the later ones of it (the one of
    # Fedora 44) as typing.SupportsInt | typing.SupportsIndex
    name = {"typing.SupportsInt": "int", "typing.SupportsIndex": "int", "typing.SupportsFloat": "float"}.get(name.split(" | ")[0], name)
    if name in simple:
        return simple[name]
    # a list or a map that pybind11 converts, which is not one that the module binds: pybind11 2.11 writes List and Dict, the
    # later versions list and dict, and pybind11 3 collections.abc.Sequence and collections.abc.Mapping
    outer, _, inner = name.removesuffix("]").partition("[")
    outer = outer.removeprefix("collections.abc.")
    if outer.lower() in ("list", "sequence"):
        return [_sample(inner)]
    if outer.lower() in ("dict", "mapping"):
        key, value = inner.split(", ")
        return {_sample(key): _sample(value)}
    if name.startswith("Vector"):
        element: str = name.removeprefix("Vector").removesuffix("Ptr")
        if element in ("String", "Int", "Uint8", "Uint32", "Uint64"):
            return [_sample("str" if element == "String" else "int")]
        return [_sample(element if element.startswith("Monero") else f"Monero{element}")]
    cls: Any = getattr(monero, name)
    if hasattr(cls, "__members__"):
        return list(cast("dict[str, Any]", cls.__members__).values())[-1]
    return cls()


@pytest.mark.unit
class TestConstructorsCompleteness(BaseTestClass):
    """Completeness of the constructors of the data classes unit tests."""

    # The keywords of a constructor are the attributes that can be set
    @pytest.mark.parametrize("cls", _data_classes(), ids=lambda c: str(c.__name__))
    def test_keywords_are_the_attributes(self, cls: type) -> None:
        assert set(_keywords(cls)) == _attributes(cls)

    # Each keyword sets its attribute
    @pytest.mark.parametrize("cls", _data_classes(), ids=lambda c: str(c.__name__))
    def test_each_keyword_sets_its_attribute(self, cls: type) -> None:
        factory: Callable[..., Any] = cls
        for name, type_name in _keywords(cls).items():
            value: Any = _sample(type_name)
            result: Any = getattr(factory(**{name: value}), name)
            if isinstance(value, list):
                items: list[Any] = cast("list[Any]", value)
                assert len(result) == 1 and result[0] == items[0], name
            elif isinstance(value, dict):
                assert dict(result.items()) == value, name
            else:
                assert result == value, name

    # The queries that a query is given refer back to it, as when they are set one by one
    def test_queries_refer_back(self) -> None:
        transfer_query: MoneroTransferQuery = MoneroTransferQuery()
        input_query: MoneroOutputQuery = MoneroOutputQuery()
        output_query: MoneroOutputQuery = MoneroOutputQuery()
        query: MoneroTxQuery = MoneroTxQuery(transfer_query=transfer_query, input_query=input_query, output_query=output_query)

        assert query.transfer_query is transfer_query and transfer_query.tx_query is query
        assert query.input_query is input_query and input_query.tx_query is query
        assert query.output_query is output_query and output_query.tx_query is query

        tx_query: MoneroTxQuery = MoneroTxQuery()
        child: MoneroTransferQuery = MoneroTransferQuery(tx_query=tx_query)
        assert child.tx_query is tx_query and tx_query.transfer_query is child

    # A transfer query is incoming or outgoing
    def test_transfer_query_direction(self) -> None:
        assert MoneroTransferQuery(outgoing=True).incoming is False
        assert MoneroTransferQuery(incoming=True, outgoing=False).incoming is True
        with pytest.raises(MoneroError, match="contradicts itself"):
            MoneroTransferQuery(incoming=True, outgoing=True)
