import logging
import pytest

from typing import Any

from monero import (
    MoneroAccountTag, MoneroBlock, MoneroBlockHeader, MoneroDaemonListener, MoneroDaemonRpc, MoneroDestination,
    MoneroIncomingTransfer, MoneroKeyImage, MoneroOutgoingTransfer, MoneroOutput, MoneroOutputQuery, MoneroOutputWallet,
    MoneroTransfer, MoneroTransferQuery, MoneroTx, MoneroTxConfig, MoneroTxQuery, MoneroTxWallet, MoneroUtils,
    MoneroWalletRpc, TxHeightComparator, VectorMoneroAccountTagPtr, VectorMoneroBlock, VectorMoneroBlockHeader, # type: ignore[import]  # noqa: F401
    VectorMoneroDestination, VectorMoneroIncomingTransfer, VectorMoneroOutgoingTransfer, VectorMoneroOutput, VectorMoneroOutputWallet, # type: ignore[import]  # noqa: F401
    VectorMoneroTransfer, VectorMoneroTx, VectorMoneroTxWallet # type: ignore[import]  # noqa: F401
)
from utils import BaseTestClass
from utils.fake_method_rpc_server import FakeMethodRpcServer

logger: logging.Logger = logging.getLogger("TestNoneArguments")

# the classes of the model that merge() and copy() are bound for, with their own objects: pybind11 passes the None of python to a
# shared_ptr as a null one, and monero-cpp dereferences what it is given, so an argument that is not optional has to refuse it
MERGEABLE: list[type] = [
    MoneroBlockHeader, MoneroBlock, MoneroTx, MoneroTxWallet, MoneroKeyImage, MoneroOutput, MoneroOutputWallet, MoneroTransfer,
    MoneroIncomingTransfer, MoneroOutgoingTransfer, MoneroTransferQuery, MoneroOutputQuery, MoneroTxQuery
]
COPYABLE: list[type] = MERGEABLE + [MoneroDestination]

# the vectors of the objects of the model, with the type of their elements
VECTORS: list[tuple[type, type]] = [
    (VectorMoneroAccountTagPtr, MoneroAccountTag),
    (VectorMoneroBlock, MoneroBlock),
    (VectorMoneroBlockHeader, MoneroBlockHeader),
    (VectorMoneroDestination, MoneroDestination),
    (VectorMoneroIncomingTransfer, MoneroIncomingTransfer),
    (VectorMoneroOutgoingTransfer, MoneroOutgoingTransfer),
    (VectorMoneroOutput, MoneroOutput),
    (VectorMoneroOutputWallet, MoneroOutputWallet),
    (VectorMoneroTransfer, MoneroTransfer),
    (VectorMoneroTx, MoneroTx),
    (VectorMoneroTxWallet, MoneroTxWallet),
]


def _id(value: Any) -> str:
    return value.__name__ if isinstance(value, type) else str(value)


@pytest.mark.unit
class TestNoneArguments(BaseTestClass):
    """Unit tests of the arguments that are not optional, which refuse None with a TypeError instead of crashing the process."""

    #region Methods

    # Can refuse None to merge
    @pytest.mark.parametrize("cls", MERGEABLE, ids=_id)
    def test_merge_none(self, cls: type) -> None:
        obj: Any = cls()
        with pytest.raises(TypeError):
            obj.merge(None)
        # the same through the class, where self is the one that is None
        with pytest.raises(TypeError):
            cls.merge(None, cls())  # type: ignore[attr-defined]

    # Can refuse a None self to copy, called from its class
    @pytest.mark.parametrize("cls", COPYABLE, ids=_id)
    def test_copy_none(self, cls: type) -> None:
        with pytest.raises(TypeError):
            cls.copy(None)  # type: ignore[attr-defined]
        # and copy what it is given
        assert type(cls().copy()) is cls

    # Can refuse None to compare a tx with another one, which python does with < and sorted()
    def test_tx_less_than_none(self) -> None:
        tx: MoneroTx = MoneroTx()
        with pytest.raises(TypeError):
            tx < None  # type: ignore[operator]  # noqa: B015
        with pytest.raises(TypeError):
            None < tx  # type: ignore[operator]  # noqa: B015
        with pytest.raises(TypeError):
            sorted([tx, None])  # type: ignore[type-var]
        # called by name it answers what python asks of an operator that does not know the other object, instead of crashing
        assert MoneroTx.__lt__(None, tx) is NotImplemented  # type: ignore[arg-type]
        assert tx.__lt__(None) is NotImplemented  # type: ignore[arg-type]
        assert (MoneroTx() < MoneroTx()) in (True, False)

    # Can refuse None to the comparator of the height of the txs
    def test_tx_height_comparator_none(self) -> None:
        tx: MoneroTx = MoneroTx()
        with pytest.raises(TypeError):
            TxHeightComparator.compare(None, tx)  # type: ignore[arg-type]
        with pytest.raises(TypeError):
            TxHeightComparator.compare(tx, None)  # type: ignore[arg-type]
        with pytest.raises(TypeError):
            TxHeightComparator.compare(None, None)  # type: ignore[arg-type]
        assert TxHeightComparator.compare(tx, MoneroTx()) in (True, False)

    # Can refuse None to decontextualize a query
    def test_decontextualize_none(self) -> None:
        with pytest.raises(TypeError):
            MoneroTxQuery.decontextualize(None)  # type: ignore[arg-type]
        assert MoneroTxQuery.decontextualize(MoneroTxQuery()) is not None

    # Can still free None, which is nothing to free, and refuse a list with None in it
    def test_free_none(self) -> None:
        MoneroUtils.free(None)  # type: ignore[call-overload]
        for argument in ([None], (MoneroBlock(), None)):
            with pytest.raises(TypeError):
                MoneroUtils.free(argument)  # type: ignore[call-overload]
        MoneroUtils.free(MoneroBlock())
        MoneroUtils.free(MoneroTx())
        MoneroUtils.free([MoneroBlock()])

    # Can refuse None to a listener of the daemon
    def test_listener_on_block_header_none(self) -> None:
        listener: MoneroDaemonListener = MoneroDaemonListener()
        with pytest.raises(TypeError):
            listener.on_block_header(None)  # type: ignore[arg-type]
        listener.on_block_header(MoneroBlockHeader())

    #endregion

    #region Vectors

    # Can refuse None as an element of the vectors of the model, wherever an element comes in, and keep what they had
    @pytest.mark.parametrize("vector_type, element_type", VECTORS, ids=lambda value: _id(value))
    def test_vector_none(self, vector_type: type, element_type: type) -> None:
        item: Any = element_type()
        vector: Any = vector_type([item])
        with pytest.raises(TypeError):
            vector.append(None)
        with pytest.raises(TypeError):
            vector.insert(0, None)
        with pytest.raises(TypeError):
            vector[0] = None
        with pytest.raises(TypeError):
            vector.extend([None])
        # the elements before the None are not added either
        with pytest.raises(TypeError):
            vector.extend([element_type(), None])
        with pytest.raises(TypeError):
            vector.extend(iter([element_type(), None]))
        with pytest.raises(TypeError):
            vector_type([None])
        with pytest.raises(TypeError):
            vector_type([element_type(), None])
        assert len(vector) == 1
        assert vector[0] is item or vector[0] == item

    # Can still add the elements to the vectors of the model that are not None
    @pytest.mark.parametrize("vector_type, element_type", VECTORS, ids=lambda value: _id(value))
    def test_vector_elements(self, vector_type: type, element_type: type) -> None:
        vector: Any = vector_type()
        vector.append(element_type())
        vector.insert(0, element_type())
        vector.extend([element_type(), element_type()])
        vector.extend(iter([element_type()]))
        assert len(vector) == 5
        vector[1] = element_type()
        assert len(vector) == 5
        # a vector and a list make a vector of the same elements
        assert len(vector_type(vector)) == 5
        assert len(vector_type([element_type(), element_type()])) == 2
        assert len(vector_type(iter([element_type()]))) == 1
        # a vector extended with itself doubles, as a list does
        vector.extend(vector)
        assert len(vector) == 10
        vector.extend(vector_type([element_type()]))
        assert len(vector) == 11

    # Can refuse None as an element of the collections of the properties, and of the keywords, and keep what they had
    def test_collection_properties_none(self) -> None:
        block: MoneroBlock = MoneroBlock()
        block.txs = [MoneroTx()]
        with pytest.raises(TypeError):
            block.txs = [None]  # type: ignore[list-item]
        with pytest.raises(TypeError):
            block.txs = [MoneroTx(), None]  # type: ignore[list-item]
        assert len(block.txs) == 1
        block.serialize()

        tx: MoneroTxWallet = MoneroTxWallet()
        with pytest.raises(TypeError):
            tx.inputs = [None]  # type: ignore[list-item]
        with pytest.raises(TypeError):
            tx.outputs = [None]  # type: ignore[list-item]
        with pytest.raises(TypeError):
            tx.incoming_transfers = [None]  # type: ignore[list-item]
        tx.serialize()
        assert tx.get_incoming_amount() == 0

        config: MoneroTxConfig = MoneroTxConfig()
        with pytest.raises(TypeError):
            config.destinations = [None]  # type: ignore[list-item]
        config.serialize()

        with pytest.raises(TypeError):
            MoneroBlock(txs=[None])  # type: ignore[list-item]
        with pytest.raises(TypeError):
            MoneroTxConfig(destinations=[None])  # type: ignore[list-item]

    # Can still set what is optional to None
    def test_optional_none(self) -> None:
        tx: MoneroTx = MoneroTx()
        tx.block = MoneroBlock()
        tx.block = None
        assert tx.block is None

        query: MoneroTxQuery = MoneroTxQuery()
        query.transfer_query = MoneroTransferQuery()
        query.transfer_query = None
        query.input_query = None
        query.output_query = None
        assert query.transfer_query is None
        MoneroTxQuery(transfer_query=None, input_query=None, output_query=None)
        MoneroTransferQuery(tx_query=None)

        output_query: MoneroOutputQuery = MoneroOutputQuery()
        output_query.set_tx_query(MoneroTxQuery(), True)
        output_query.set_tx_query(None, True)
        assert output_query.tx_query is None

    #endregion

    #region Daemon and wallet rpc

    # Can refuse None as the connection of a client
    def test_client_connection_none(self) -> None:
        with pytest.raises(TypeError):
            MoneroDaemonRpc(None)  # type: ignore[call-overload]
        with pytest.raises(TypeError):
            MoneroWalletRpc(None)  # type: ignore[call-overload]

    # Can refuse None as the config of a wallet to create or to open, and as a ban, without a request
    def test_client_arguments_none(self) -> None:
        with FakeMethodRpcServer() as server:
            wallet: MoneroWalletRpc = MoneroWalletRpc(server.uri)
            with pytest.raises(TypeError):
                wallet.create_wallet(None)  # type: ignore[arg-type]
            with pytest.raises(TypeError):
                wallet.open_wallet(None)  # type: ignore[call-overload]
            daemon: MoneroDaemonRpc = MoneroDaemonRpc(server.uri)
            with pytest.raises(TypeError):
                daemon.set_peer_ban(None)  # type: ignore[arg-type]
            assert server.methods == []

    # Can refuse None in the lists that are not vectors of the module, without a request
    def test_client_lists_none(self) -> None:
        with FakeMethodRpcServer() as server:
            wallet: MoneroWalletRpc = MoneroWalletRpc(server.uri)
            daemon: MoneroDaemonRpc = MoneroDaemonRpc(server.uri)
            for call in (
                lambda: wallet.import_key_images([None]),  # type: ignore[list-item]
                lambda: wallet.import_key_images([MoneroKeyImage(), None]),  # type: ignore[list-item]
                lambda: wallet.relay_txs([None]),  # type: ignore[list-item]
                lambda: daemon.set_peer_bans([None]),  # type: ignore[list-item]
                lambda: daemon.add_auxiliary_pow("blob", [None]),  # type: ignore[list-item]
            ):
                with pytest.raises(TypeError):
                    call()
            assert server.methods == []

    #endregion
