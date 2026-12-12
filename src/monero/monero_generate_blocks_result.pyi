from .serializable_struct import SerializableStruct


class MoneroGenerateBlocksResult(SerializableStruct):
    """Models the result of generating blocks."""

    block_hashes: list[str]
    """Generated block hashes."""
    height: int | None
    """New chain height."""

    def __init__(self, *, block_hashes: list[str] | None = None, height: int | None = None) -> None:
        """
        Initialize a Monero generate blocks result. The attributes that are not given keep the values of an empty one.

        :param list[str]|None block_hashes: generated block hashes.
        :param int|None height: new chain height.
        """
        ...

    @staticmethod
    def deserialize(json: str) -> MoneroGenerateBlocksResult:
        """
        Deserialize a MoneroGenerateBlocksResult from a JSON string.

        :param str json: MoneroGenerateBlocksResult in JSON format.
        :returns MoneroGenerateBlocksResult: deserialized instance.
        :raises MoneroError: if `json` is not valid JSON. JSON of another shape is not checked.
        """
        ...
