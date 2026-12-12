from typing_extensions import override

from .monero_block_header import MoneroBlockHeader
from .monero_tx import MoneroTx


class MoneroBlock(MoneroBlockHeader):
    """Models a Monero block in the blockchain."""

    hex: str | None
    """Hexadecimal blob of block information."""
    miner_tx: MoneroTx | None
    """Miner transaction information."""
    tx_hashes: list[str]
    """List of hashes of non-coinbase transactions in the block."""
    txs: list[MoneroTx]
    """List of non-coinbase transactions in the block."""

    @override
    @staticmethod
    def deserialize(json: str) -> MoneroBlock:
        """
        Deserialize a MoneroBlock from a JSON string.

        :param str json: MoneroBlock in JSON format.
        :returns MoneroBlock: deserialized instance.
        :raises MoneroError: if `json` is not valid JSON. JSON of another shape is not checked.
        """
        ...

    def __init__(
        self, *,
        hash: str | None = None,
        height: int | None = None,
        timestamp: int | None = None,
        size: int | None = None,
        weight: int | None = None,
        long_term_weight: int | None = None,
        depth: int | None = None,
        difficulty_high: int | None = None,
        difficulty_low: int | None = None,
        cumulative_difficulty_high: int | None = None,
        cumulative_difficulty_low: int | None = None,
        major_version: int | None = None,
        minor_version: int | None = None,
        nonce: int | None = None,
        miner_tx_hash: str | None = None,
        num_txs: int | None = None,
        orphan_status: bool | None = None,
        prev_hash: str | None = None,
        reward: int | None = None,
        pow_hash: str | None = None,
        hex: str | None = None,
        miner_tx: MoneroTx | None = None,
        txs: list[MoneroTx] | None = None,
        tx_hashes: list[str] | None = None
    ) -> None:
        """
        Initialize a Monero block. The attributes that are not given keep the values of an empty one.

        :param str|None hash: the hash of this block.
        :param int|None height: the number of blocks preceding this block on the blockchain.
        :param int|None timestamp: the unix time at which the block was recorded into the blockchain.
        :param int|None size: backward compatibility, same as `weight`, use that instead.
        :param int|None weight: the adjusted block size, in bytes. This is the raw size, plus a positive adjustment for any Bulletproof transactions with more than 2 outputs.
        :param int|None long_term_weight: the long term block weight, based on the median weight of the preceding 100000 blocks.
        :param int|None depth: the number of blocks succeeding this block on the blockchain. A larger number means an older block.
        :param int|None difficulty_high: the strength of the Monero network based on mining power.
        :param int|None difficulty_low: the strength of the Monero network based on mining power.
        :param int|None cumulative_difficulty_high: cumulative difficulty of all blocks up to the block in the reply.
        :param int|None cumulative_difficulty_low: cumulative difficulty of all blocks up to the block in the reply.
        :param int|None major_version: the major version of the monero protocol at this block height.
        :param int|None minor_version: the minor version of the monero protocol at this block height.
        :param int|None nonce: A cryptographic random one-time number used in mining a Monero block.
        :param str|None miner_tx_hash: the hash of this block's coinbase transaction.
        :param int|None num_txs: number of transactions included in this block.
        :param bool|None orphan_status: if `True`, this block is not part of the longest chain.
        :param str|None prev_hash: the hash of the block immediately preceding this block in the chain.
        :param int|None reward: the amount of atomic-units rewarded to the miner. The reward is the sum of new coins created (the emission) and fees paid by transactions in this block. Note: 1 XMR = 1e12 atomic-units.
        :param str|None pow_hash: the hash, as a hexadecimal string, calculated from the block as proof-of-work.
        :param str|None hex: hexadecimal blob of block information.
        :param MoneroTx|None miner_tx: miner transaction information.
        :param list[MoneroTx]|None txs: list of non-coinbase transactions in the block.
        :param list[str]|None tx_hashes: list of hashes of non-coinbase transactions in the block.
        """
        ...

    @override
    def copy(self) -> MoneroBlock:
        """
        Copy current block.

        :returns MoneroBlock: copied block.
        """
        ...

    def merge(self, other: MoneroBlock) -> None: # type: ignore[override]
        """
        Merge current block with another one.

        :param MoneroBlock other: other block to merge with.
        :raises MoneroError: on reconciliation error.
        """
        ...
