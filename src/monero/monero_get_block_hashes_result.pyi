from .serializable_struct import SerializableStruct


class MoneroGetBlockHashesResult(SerializableStruct):
    """Models the result of getting block hashes."""

    hashes: list[str]
    """The requested block hashes, starting at (and including) the last block in common with the request."""
    start_height: int | None
    """The height of the first hash in `hashes`."""
    current_height: int | None
    """The daemon's chain height at request time."""

    @staticmethod
    def deserialize(json: str) -> MoneroGetBlockHashesResult:
        """
        Deserialize a MoneroGetBlockHashesResult from a JSON string.

        :param str json: MoneroGetBlockHashesResult in JSON format.
        :returns MoneroGetBlockHashesResult: deserialized instance.
        :raises MoneroError: if `json` is not valid JSON. JSON of another shape is not checked.
        """
        ...

    def __init__(self, *, hashes: list[str] | None = None, start_height: int | None = None, current_height: int | None = None) -> None:
        """
        Initialize a Monero get block hashes result. The attributes that are not given keep the values of an empty one.

        :param list[str]|None hashes: the requested block hashes, starting at (and including) the last block in common with the request.
        :param int|None start_height: the height of the first hash in `hashes`.
        :param int|None current_height: the daemon's chain height at request time.
        """
        ...
