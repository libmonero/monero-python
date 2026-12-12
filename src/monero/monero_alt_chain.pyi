from .serializable_struct import SerializableStruct


class MoneroAltChain(SerializableStruct):
    """Models an alternative chain seen by the node."""

    block_hashes: list[str]
    """List of all block hashes in the alternative chain that are not in the main chain."""
    difficulty_low: int | None
    """Cumulative difficulty of all blocks in the alternative chain (Least-significant 64 bits of 128-bit integer)."""
    difficulty_high: int | None
    """Cumulative difficulty of all blocks in the alternative chain (Most-significant 64 bits of the 128-bit integer)."""
    height: int | None
    """The block height of the first diverging block of this alternative chain."""
    length: int | None
    """The length in blocks of this alternative chain, after divergence."""
    main_chain_parent_block_hash: str | None
    """The hash of the greatest height block that is shared between the alternative chain and the main chain."""

    @staticmethod
    def deserialize(json: str) -> MoneroAltChain:
        """
        Deserialize a MoneroAltChain from a JSON string.

        :param str json: MoneroAltChain in JSON format.
        :returns MoneroAltChain: deserialized instance.
        :raises MoneroError: if `json` is not valid JSON. JSON of another shape is not checked.
        """
        ...

    def __init__(
        self, *,
        block_hashes: list[str] | None = None,
        difficulty_low: int | None = None,
        difficulty_high: int | None = None,
        height: int | None = None,
        length: int | None = None,
        main_chain_parent_block_hash: str | None = None
    ) -> None:
        """
        Initialize a Monero alt chain. The attributes that are not given keep the values of an empty one.

        :param list[str]|None block_hashes: list of all block hashes in the alternative chain that are not in the main chain.
        :param int|None difficulty_low: cumulative difficulty of all blocks in the alternative chain (Least-significant 64 bits of 128-bit integer).
        :param int|None difficulty_high: cumulative difficulty of all blocks in the alternative chain (Most-significant 64 bits of the 128-bit integer).
        :param int|None height: the block height of the first diverging block of this alternative chain.
        :param int|None length: the length in blocks of this alternative chain, after divergence.
        :param str|None main_chain_parent_block_hash: the hash of the greatest height block that is shared between the alternative chain and the main chain.
        """
        ...
