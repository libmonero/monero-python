from typing_extensions import override

from .monero_tx_wallet import MoneroTxWallet
from .monero_output_query import MoneroOutputQuery
from .monero_transfer_query import MoneroTransferQuery
from .monero_incoming_transfer import MoneroIncomingTransfer
from .monero_outgoing_transfer import MoneroOutgoingTransfer
from .monero_output import MoneroOutput


class MoneroTxQuery(MoneroTxWallet):
    """
    Configures a query to retrieve transactions.

    All transactions are returned except those that do not meet the criteria defined in this query.
    """

    has_payment_id: bool | None
    """Get transactions that have a payment id."""
    hashes: list[str]
    """Get transactions by hashes."""
    height: int | None
    """Get transactions by height."""
    include_outputs: bool | None
    """Include outputs in transaction data."""
    input_query: MoneroOutputQuery | None
    """Query to apply on transaction inputs."""
    is_incoming: bool | None
    """Include incoming transactions."""
    is_outgoing: bool | None
    """Include outgoing transactions."""
    max_height: int | None
    """Get transactions below max height."""
    min_height: int | None
    """Get transactions above max height."""
    output_query: MoneroOutputQuery | None
    """Query to apply on transaction outputs."""
    payment_ids: list[str]
    """Get transactions with specific payment ids."""
    transfer_query: MoneroTransferQuery | None
    """Query to apply on transaction wallet transfer."""

    @staticmethod
    def decontextualize(query: MoneroTxQuery) -> MoneroTxQuery:
        """
        Remove query criteria which require looking up other transfers/outputs to fulfill the query.

        Clears `is_incoming`, `is_outgoing`, `transfer_query`, `input_query` and `output_query`.
        Mutates `query` in place.

        :param MoneroTxQuery query: the query to decontextualize.
        :returns MoneroTxQuery: a reference to `query`, for convenience.
        """
        ...

    @staticmethod
    def deserialize_from_block(tx_query_json: str) -> MoneroTxQuery:
        """
        Deserialize transaction query from JSON string.

        :param str tx_query_json: tx query as JSON string.
        :returns MoneroTxQuery: deserialized tx query.
        :raises MoneroError: if `tx_query_json` is not valid JSON.
        """
        ...

    @override
    @staticmethod
    def deserialize(json: str) -> MoneroTxQuery:
        """
        Deserialize a MoneroTxQuery from a JSON string.

        :param str json: MoneroTxQuery in JSON format.
        :returns MoneroTxQuery: deserialized instance.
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
        extra_hex: str | None = None,
        hashes: list[str] | None = None,
        has_payment_id: bool | None = None,
        payment_ids: list[str] | None = None,
        height: int | None = None,
        min_height: int | None = None,
        max_height: int | None = None,
        include_outputs: bool | None = None,
        transfer_query: MoneroTransferQuery | None = None,
        input_query: MoneroOutputQuery | None = None,
        output_query: MoneroOutputQuery | None = None
    ) -> None:
        """
        Initialize a Monero transaction query. The attributes that are not given keep the values of an empty one.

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
        :param bool|None is_incoming: include incoming transactions.
        :param bool|None is_outgoing: include outgoing transactions.
        :param list[MoneroIncomingTransfer]|None incoming_transfers: list of incoming transfer.
        :param MoneroOutgoingTransfer|None outgoing_transfer: the outgoing transfer related to this transaction.
        :param str|None note: transaction note.
        :param int|None input_sum: total input sum.
        :param int|None output_sum: the total output amount sum originated from this transaction.
        :param str|None change_address: address to which the change amount of the transaction was sent.
        :param int|None change_amount: change amount of the transaction.
        :param int|None num_dummy_outputs: number of decoys of the transactions.
        :param str|None extra_hex: extra information about the transaction in hexadecimal format.
        :param list[str]|None hashes: get transactions by hashes.
        :param bool|None has_payment_id: get transactions that have a payment id.
        :param list[str]|None payment_ids: get transactions with specific payment ids.
        :param int|None height: get transactions by height.
        :param int|None min_height: get transactions above max height.
        :param int|None max_height: get transactions below max height.
        :param bool|None include_outputs: include outputs in transaction data.
        :param MoneroTransferQuery|None transfer_query: query to apply on transaction wallet transfer.
        :param MoneroOutputQuery|None input_query: query to apply on transaction inputs.
        :param MoneroOutputQuery|None output_query: query to apply on transaction outputs.
        """
        ...

    @override
    def copy(self) -> MoneroTxQuery:
        """
        Copy current transaction query.

        :returns MoneroTxQuery: tx query copy.
        """
        ...

    def meets_criteria(self, tx: MoneroTxWallet, query_children: bool = True) -> bool:
        """
        Check if transaction wallet meets all criteria defined in this query.

        :param MoneroTxWallet tx: Tx to check if meets criteria defined in this query.
        :param bool query_children: Query child data.
        :returns bool: `True` if `tx` meets all criteria defined in this query, `False` otherwise.
        """
        ...
