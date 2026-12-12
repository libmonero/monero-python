from .serializable_struct import SerializableStruct


class MoneroBlockTemplate(SerializableStruct):
    """Monero block template to mine."""

    block_hashing_blob: str | None
    """Blob on which to try to find a valid nonce."""
    block_template_blob: str | None
    """Blob on which to try to mine a new block."""
    difficulty_low: int | None
    """Network difficulty (Least-significant 64 bits of 128-bit integer)."""
    difficulty_high: int | None
    """Network difficulty (Most-significant 64 bits of 128-bit integer)."""
    expected_reward: int | None
    """Coinbase reward expected to be received if block is successfully mined."""
    height: int | None
    """Height on which to mine."""
    next_seed_hash: str | None
    """Hash of the next block to use as seed for Random-X proof-of-work."""
    prev_hash: str | None
    """Hash of the most recent block on which to mine the next block."""
    reserved_offset: int | None
    """
    Byte offset into `block_template_blob` of the `reserve_size` scratch bytes the daemon
    left free in the coinbase transaction's extra field, where a pool writes its own data
    (e.g. an extra-nonce it varies to search the nonce space).
    """
    seed_hash: str | None
    """Hash of block to use as seed for Random-X proof-of-work."""
    seed_height: int | None
    """Height of block to use as seed for Random-X proof-of-work."""

    @staticmethod
    def deserialize(json: str) -> MoneroBlockTemplate:
        """
        Deserialize a MoneroBlockTemplate from a JSON string.

        :param str json: MoneroBlockTemplate in JSON format.
        :returns MoneroBlockTemplate: deserialized instance.
        :raises MoneroError: if `json` is not valid JSON. JSON of another shape is not checked.
        """
        ...

    def __init__(
        self, *,
        block_template_blob: str | None = None,
        block_hashing_blob: str | None = None,
        difficulty_low: int | None = None,
        difficulty_high: int | None = None,
        expected_reward: int | None = None,
        height: int | None = None,
        prev_hash: str | None = None,
        reserved_offset: int | None = None,
        seed_height: int | None = None,
        seed_hash: str | None = None,
        next_seed_hash: str | None = None
    ) -> None:
        """
        Initialize a Monero block template. The attributes that are not given keep the values of an empty one.

        :param str|None block_template_blob: blob on which to try to mine a new block.
        :param str|None block_hashing_blob: blob on which to try to find a valid nonce.
        :param int|None difficulty_low: network difficulty (Least-significant 64 bits of 128-bit integer).
        :param int|None difficulty_high: network difficulty (Most-significant 64 bits of 128-bit integer).
        :param int|None expected_reward: coinbase reward expected to be received if block is successfully mined.
        :param int|None height: height on which to mine.
        :param str|None prev_hash: hash of the most recent block on which to mine the next block.
        :param int|None reserved_offset: byte offset into `block_template_blob` of the `reserve_size` scratch bytes the daemon left free in the coinbase transaction's extra field, where a pool writes its own data (e.g. an extra-nonce it varies to search the nonce space).
        :param int|None seed_height: height of block to use as seed for Random-X proof-of-work.
        :param str|None seed_hash: hash of block to use as seed for Random-X proof-of-work.
        :param str|None next_seed_hash: hash of the next block to use as seed for Random-X proof-of-work.
        """
        ...
