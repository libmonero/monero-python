from typing_extensions import override

from .monero_rpc_payment_info import MoneroRpcPaymentInfo
from .monero_tx import MoneroTx


class MoneroMinerData(MoneroRpcPaymentInfo):
    """Data needed to construct a block template for mining, e.g. for a pool that assembles its own block templates."""

    major_version: int | None
    """The next block's major version."""
    height: int | None
    """The height of the next block to mine."""
    prev_hash: str | None
    """The hash of the previous (current top) block."""
    seed_hash: str | None
    """The seed hash used to select the RandomX dataset/cache."""
    difficulty: str | None
    """The next block's difficulty as a hex string, e.g. "0x1f4"."""
    median_weight: int | None
    """The median block weight used for penalty calculations."""
    already_generated_coins: int | None
    """The total coins emitted so far, in atomic-units."""
    tx_pool_backlog: list[MoneroTx]
    """The transactions currently in the pool eligible for the next block."""

    @override
    @staticmethod
    def deserialize(json: str) -> MoneroMinerData:
        """
        Deserialize a MoneroMinerData from a JSON string.

        :param str json: MoneroMinerData in JSON format.
        :returns MoneroMinerData: deserialized instance.
        :raises MoneroError: if `json` is not valid JSON. JSON of another shape is not checked.
        """
        ...

    def __init__(
        self, *,
        credits: int | None = None,
        top_block_hash: str | None = None,
        major_version: int | None = None,
        height: int | None = None,
        prev_hash: str | None = None,
        seed_hash: str | None = None,
        difficulty: str | None = None,
        median_weight: int | None = None,
        already_generated_coins: int | None = None,
        tx_pool_backlog: list[MoneroTx] | None = None
    ) -> None:
        """
        Initialize a Monero miner data. The attributes that are not given keep the values of an empty one.

        :param int|None credits: if payment for RPC is enabled, the number of credits available to the requesting client. Otherwise, 0.
        :param str|None top_block_hash: if payment for RPC is enabled, the hash of the highest block in the chain. Otherwise, `None`.
        :param int|None major_version: the next block's major version.
        :param int|None height: the height of the next block to mine.
        :param str|None prev_hash: the hash of the previous (current top) block.
        :param str|None seed_hash: the seed hash used to select the RandomX dataset/cache.
        :param str|None difficulty: the next block's difficulty as a hex string, e.g. "0x1f4".
        :param int|None median_weight: the median block weight used for penalty calculations.
        :param int|None already_generated_coins: the total coins emitted so far, in atomic-units.
        :param list[MoneroTx]|None tx_pool_backlog: the transactions currently in the pool eligible for the next block.
        """
        ...
