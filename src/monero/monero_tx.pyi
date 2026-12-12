import typing

from .serializable_struct import SerializableStruct
from .monero_block import MoneroBlock
from .monero_output import MoneroOutput


class MoneroTx(SerializableStruct):
    """Models a Monero transaction on the blockchain."""

    DEFAULT_ID: typing.Final[str]
    """Default tx id, the hash of 64 zeros that a daemon gives to a tx that is not in a block."""
    DEFAULT_PAYMENT_ID: typing.Final[str]
    """Default tx payment id"""
    block: MoneroBlock | None
    """Block including the transaction."""
    common_tx_sets: str | None
    """A hexadecimal string representing a set of unsigned transactions, or a set of signing keys used in a multisig transaction."""
    extra: list[int]
    """Usually called the `payment ID` but can be used to include any random 32 bytes."""
    fee: int | None
    """The amount of the mining fee included in the transaction, in atomic-units."""
    full_hex: str | None
    """Full transaction information as a hex string."""
    hash: str | None
    """The transaction hash."""
    in_tx_pool: bool | None
    """States if the transaction is in pool (`True`) or included in a block (`False`)."""
    inputs: list[MoneroOutput]
    """List of inputs into transaction."""
    is_confirmed: bool | None
    """States if the transaction included in a block (`True`) or is in pool (`False`)."""
    is_double_spend_seen: bool | None
    """States if the transaction is a double-spend (`True`) or not (`False`)."""
    is_failed: bool | None
    """Indicates if the transaction validation has previously failed."""
    is_kept_by_block: bool | None
    """States if the transaction was included in a block at least once (`True`) or not (`False`)."""
    is_locked: bool | None
    """Indicates if the transaction is locked."""
    is_miner_tx: bool | None
    """States if the transaction is a coinbase-transaction (`True`) or not (`False`)."""
    is_relayed: bool | None
    """States if the transaction was relayed (`True`) or not (`False`)."""
    key: str | None
    """The transaction key."""
    last_failed_hash: str | None
    """If the transaction validation has previously failed, this tells the previous transaction hash."""
    last_failed_height: int | None
    """If the transaction validation has previously failed, this tells at what height that occurred."""
    last_relayed_timestamp: int | None
    """Last unix time at which the transaction has been relayed."""
    max_used_block_hash: str | None
    """Tells the hash of the most recent block with an output used in this transaction."""
    max_used_block_height: int | None
    """Tells the height of the most recent block with an output used in this transaction."""
    metadata: str | None
    """Transaction metadata."""
    num_confirmations: int | None
    """Number of network confirmations."""
    output_indices: list[int]
    """Global (on-chain) output index of each of this transaction's outputs, in order; the indices by which the outputs are referenced as ring members."""
    outputs: list[MoneroOutput]
    """Transaction outputs."""
    payment_id: str | None
    """Payment ID for this transaction."""
    prunable_hash: str | None
    """Keccak-256 hash of the prunable portion of the block."""
    prunable_hex: str | None
    """Prunable block encoded as a hex string."""
    pruned_hex: str | None
    """Pruned block encoded as hex string."""
    rct_sig_prunable: str | None
    """Prunable ring signature."""
    rct_signatures: str | None
    """Signatures used in ring signature to hide the true origin of the transaction."""
    received_timestamp: int | None
    """Unix time at which the transaction has been received."""
    relay: bool | None
    """States if this transaction should be relayed (`True`) or not (`False`)."""
    ring_size: int | None
    """The ring size of this transaction."""
    signatures: list[str]
    """List of signatures used in ring signature to hide the true origin of the transaction."""
    size: int | None
    """Backward compatibility, same as `weight`, use that instead."""
    unlock_time: int | None
    """If not `0`, this tells when the transaction outputs are spendable."""
    version: int | None
    """Transaction version."""
    weight: int | None
    """The weight of this transaction in bytes."""

    @staticmethod
    def deserialize(json: str) -> MoneroTx:
        """
        Deserialize a MoneroTx from a JSON string.

        :param str json: MoneroTx in JSON format.
        :returns MoneroTx: deserialized instance.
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
        signatures: list[str] | None = None
    ) -> None:
        """
        Initialize a Monero transaction. The attributes that are not given keep the values of an empty one.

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
        """
        ...

    def copy(self) -> MoneroTx:
        """
        Copy current tx.

        :returns MoneroTx: tx copy.
        """
        ...

    def get_height(self) -> int | None:
        """
        Get the transaction height.

        :returns int | None: The height of the transaction, if known.
        """
        ...

    def merge(self, other: MoneroTx) -> None:
        """
        Merge current tx with another one.

        :param MoneroTx other: other tx to merge with.
        :raises MoneroError: if the two objects disagree on a value that must be the same, for instance two transactions with different hashes.
        """
        ...

    def __lt__(self, other: MoneroTx) -> bool:
        """
        Compare this tx to another by height (see `TxHeightComparator`).

        :param MoneroTx other: tx to compare against.

        :returns bool: `True` if this tx sorts before `other`.
        """
        ...
