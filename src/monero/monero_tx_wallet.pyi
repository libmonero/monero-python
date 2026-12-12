import typing
from typing_extensions import override

from .monero_tx import MoneroTx
from .monero_incoming_transfer import MoneroIncomingTransfer
from .monero_outgoing_transfer import MoneroOutgoingTransfer
from .monero_tx_set import MoneroTxSet
from .monero_output_query import MoneroOutputQuery
from .monero_output_wallet import MoneroOutputWallet
from .monero_transfer import MoneroTransfer
from .monero_transfer_query import MoneroTransferQuery
from .monero_output import MoneroOutput


class MoneroTxWallet(MoneroTx):
    """Models a Monero transaction in the context of a wallet."""

    change_address: str | None
    """Address to which the change amount of the transaction was sent."""
    change_amount: int | None
    """Change amount of the transaction."""
    extra_hex: str | None
    """Extra information about the transaction in hexadecimal format."""
    incoming_transfers: list[MoneroIncomingTransfer]
    """List of incoming transfer."""
    input_sum: int | None
    """Total input sum."""
    is_incoming: bool | None
    """Indicates if the transaction has incoming transfers."""
    is_outgoing: bool | None
    """Indicated if the transaction has outgoing transfer."""
    note: str | None
    """Transaction note."""
    num_dummy_outputs: int | None
    """Number of decoys of the transactions."""
    outgoing_transfer: MoneroOutgoingTransfer | None
    """The outgoing transfer related to this transaction."""
    output_sum: int | None
    """The total output amount sum originated from this transaction."""
    tx_set: MoneroTxSet | None
    """Set of transactions related to current tx."""

    @override
    @staticmethod
    def deserialize(json: str) -> MoneroTxWallet:
        """
        Deserialize a MoneroTxWallet from a JSON string.

        :param str json: MoneroTxWallet in JSON format.
        :returns MoneroTxWallet: deserialized instance.
        :raises MoneroError: if `json` is not valid JSON. JSON of another shape is not checked.
        """
        ...

    def __init__(
        self, *,
        hash: str | None = None,
        version: int | None = None,
        is_miner_tx: bool | None = None,
        payment_id: str | None = None,
        fee: int | None = None,
        ring_size: int | None = None,
        relay: bool | None = None,
        is_relayed: bool | None = None,
        is_confirmed: bool | None = None,
        in_tx_pool: bool | None = None,
        is_locked: bool | None = None,
        num_confirmations: int | None = None,
        unlock_time: int | None = None,
        last_relayed_timestamp: int | None = None,
        received_timestamp: int | None = None,
        is_double_spend_seen: bool | None = None,
        key: str | None = None,
        full_hex: str | None = None,
        pruned_hex: str | None = None,
        prunable_hex: str | None = None,
        prunable_hash: str | None = None,
        size: int | None = None,
        weight: int | None = None,
        inputs: list[MoneroOutput] | None = None,
        outputs: list[MoneroOutput] | None = None,
        output_indices: list[int] | None = None,
        metadata: str | None = None,
        common_tx_sets: str | None = None,
        extra: list[int] | None = None,
        rct_signatures: str | None = None,
        rct_sig_prunable: str | None = None,
        is_kept_by_block: bool | None = None,
        is_failed: bool | None = None,
        last_failed_height: int | None = None,
        last_failed_hash: str | None = None,
        max_used_block_height: int | None = None,
        max_used_block_hash: str | None = None,
        signatures: list[str] | None = None,
        is_incoming: bool | None = None,
        is_outgoing: bool | None = None,
        incoming_transfers: list[MoneroIncomingTransfer] | None = None,
        outgoing_transfer: MoneroOutgoingTransfer | None = None,
        note: str | None = None,
        input_sum: int | None = None,
        output_sum: int | None = None,
        change_address: str | None = None,
        change_amount: int | None = None,
        num_dummy_outputs: int | None = None,
        extra_hex: str | None = None
    ) -> None:
        """
        Initialize a Monero transaction wallet. The attributes that are not given keep the values of an empty one.

        :param str|None hash: the transaction hash.
        :param int|None version: transaction version.
        :param bool|None is_miner_tx: states if the transaction is a coinbase-transaction (`True`) or not (`False`).
        :param str|None payment_id: payment ID for this transaction.
        :param int|None fee: the amount of the mining fee included in the transaction, in atomic-units.
        :param int|None ring_size: the ring size of this transaction.
        :param bool|None relay: states if this transaction should be relayed (`True`) or not (`False`).
        :param bool|None is_relayed: states if the transaction was relayed (`True`) or not (`False`).
        :param bool|None is_confirmed: states if the transaction included in a block (`True`) or is in pool (`False`).
        :param bool|None in_tx_pool: states if the transaction is in pool (`True`) or included in a block (`False`).
        :param bool|None is_locked: indicates if the transaction is locked.
        :param int|None num_confirmations: number of network confirmations.
        :param int|None unlock_time: if not `0`, this tells when the transaction outputs are spendable.
        :param int|None last_relayed_timestamp: last unix time at which the transaction has been relayed.
        :param int|None received_timestamp: unix time at which the transaction has been received.
        :param bool|None is_double_spend_seen: states if the transaction is a double-spend (`True`) or not (`False`).
        :param str|None key: the transaction key.
        :param str|None full_hex: full transaction information as a hex string.
        :param str|None pruned_hex: pruned block encoded as hex string.
        :param str|None prunable_hex: prunable block encoded as a hex string.
        :param str|None prunable_hash: keccak-256 hash of the prunable portion of the block.
        :param int|None size: backward compatibility, same as `weight`, use that instead.
        :param int|None weight: the weight of this transaction in bytes.
        :param list[MoneroOutput]|None inputs: list of inputs into transaction.
        :param list[MoneroOutput]|None outputs: transaction outputs.
        :param list[int]|None output_indices: global (on-chain) output index of each of this transaction's outputs, in order; the indices by which the outputs are referenced as ring members.
        :param str|None metadata: transaction metadata.
        :param str|None common_tx_sets: A hexadecimal string representing a set of unsigned transactions, or a set of signing keys used in a multisig transaction.
        :param list[int]|None extra: usually called the `payment ID` but can be used to include any random 32 bytes.
        :param str|None rct_signatures: signatures used in ring signature to hide the true origin of the transaction.
        :param str|None rct_sig_prunable: prunable ring signature.
        :param bool|None is_kept_by_block: states if the transaction was included in a block at least once (`True`) or not (`False`).
        :param bool|None is_failed: indicates if the transaction validation has previously failed.
        :param int|None last_failed_height: if the transaction validation has previously failed, this tells at what height that occurred.
        :param str|None last_failed_hash: if the transaction validation has previously failed, this tells the previous transaction hash.
        :param int|None max_used_block_height: tells the height of the most recent block with an output used in this transaction.
        :param str|None max_used_block_hash: tells the hash of the most recent block with an output used in this transaction.
        :param list[str]|None signatures: list of signatures used in ring signature to hide the true origin of the transaction.
        :param bool|None is_incoming: indicates if the transaction has incoming transfers.
        :param bool|None is_outgoing: indicated if the transaction has outgoing transfer.
        :param list[MoneroIncomingTransfer]|None incoming_transfers: list of incoming transfer.
        :param MoneroOutgoingTransfer|None outgoing_transfer: the outgoing transfer related to this transaction.
        :param str|None note: transaction note.
        :param int|None input_sum: total input sum.
        :param int|None output_sum: the total output amount sum originated from this transaction.
        :param str|None change_address: address to which the change amount of the transaction was sent.
        :param int|None change_amount: change amount of the transaction.
        :param int|None num_dummy_outputs: number of decoys of the transactions.
        :param str|None extra_hex: extra information about the transaction in hexadecimal format.
        """
        ...

    @override
    def copy(self) -> MoneroTxWallet:
        """
        Copy current tx wallet.

        :returns MoneroTxWallet: tx wallet copy.
        """
        ...

    def filter_inputs_wallet(self, query: MoneroOutputQuery) -> list[MoneroOutputWallet]:
        """
        Filter this tx's inputs in place, keeping only those that meet the query.

        :param MoneroOutputQuery query: query to filter inputs with.
        :returns list[MoneroOutputWallet]: inputs that meet all criteria defined in `query`.
        """
        ...

    def filter_outputs_wallet(self, query: MoneroOutputQuery) -> list[MoneroOutputWallet]:
        """
        Get outputs filtered by query.

        :param MoneroOutputQuery query: query to filter outputs with.
        :returns list[MoneroOutputWallet]: outputs that meets all criteria defined in `query`.
        """
        ...

    def filter_transfers(self, query: MoneroTransferQuery) -> list[MoneroTransfer]:
        """
        Get transfers filtered by query.

        :param MoneroTransferQuery query: query to filter transfers with.
        :returns list[MoneroTransfer]: transfers that meets all criteria defined in `query`.
        """
        ...

    @typing.overload
    def get_outputs_wallet(self) -> list[MoneroOutputWallet]:
        """
        Get wallet outputs from current wallet tx.

        :returns list[MoneroOutputWallet]: wallet outputs defined in current tx.
        """
        ...

    @typing.overload
    def get_outputs_wallet(self, query: MoneroOutputQuery) -> list[MoneroOutputWallet]:
        """
        Get wallet outputs filtered by query.

        :param MoneroOutputQuery query: query to filter outputs with.
        :returns list[MoneroOutputWallet]: wallet outputs filtered by query.
        """
        ...
    @typing.overload
    def get_inputs_wallet(self) -> list[MoneroOutputWallet]:
        """
        Get wallet inputs from current wallet tx.

        :returns list[MoneroOutputWallet]: wallet inputs defined in current tx.
        """
        ...

    @typing.overload
    def get_inputs_wallet(self, query: MoneroOutputQuery) -> list[MoneroOutputWallet]:
        """
        Get wallet inputs filtered by query.

        :param MoneroOutputQuery query: query to filter inputs with.
        :returns list[MoneroOutputWallet]: wallet inputs filtered by query.
        """
        ...

    @typing.overload
    def get_transfers(self) -> list[MoneroTransfer]:
        """
        Get all transfers defined in current wallet tx.

        :returns list[MoneroTransfer]: transfers from tx.
        """
        ...

    @typing.overload
    def get_transfers(self, query: MoneroTransferQuery) -> list[MoneroTransfer]:
        """
        Get wallet transfers filtered by query.

        :param MoneroTransferQuery query: query to filter transfers with.
        :returns list[MoneroTransfer]: wallet transfers filtered by query.
        """
        ...

    def get_incoming_amount(self) -> int:
        """
        Get total amount received in current tx.

        :returns int: total amount received in current wallet tx.
        """
        ...

    def get_outgoing_amount(self) -> int:
        """
        Get total amount spent in current tx.

        :returns int: total amount spent in current wallet tx.
        """
        ...

    def merge(self, tgt: MoneroTxWallet) -> None: # type: ignore[override]
        """
        Merge current wallet tx with another one.

        :param MoneroTxWallet tgt: another wallet tx to merge with.
        :raises MoneroError: if the two objects disagree on a value that must be the same, for instance two transactions with different hashes.
        """
        ...
