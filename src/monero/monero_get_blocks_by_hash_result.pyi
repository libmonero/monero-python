from .serializable_struct import SerializableStruct
from .monero_block import MoneroBlock


class MoneroGetBlocksByHashResult(SerializableStruct):
    """Models the result of getting blocks by hash."""

    blocks: list[MoneroBlock]
    """The retrieved blocks."""
    current_height: int | None
    """The daemon's chain height at request time."""

    @staticmethod
    def deserialize(json: str) -> MoneroGetBlocksByHashResult:
        """
        Deserialize a MoneroGetBlocksByHashResult from a JSON string.

        :param str json: MoneroGetBlocksByHashResult in JSON format.
        :returns MoneroGetBlocksByHashResult: deserialized instance.
        :raises MoneroError: if `json` is not valid JSON. JSON of another shape is not checked.
        """
        ...

    def __init__(self, *, blocks: list[MoneroBlock] | None = None, current_height: int | None = None) -> None:
        """
        Initialize a Monero get blocks by hash result. The attributes that are not given keep the values of an empty one.

        :param list[MoneroBlock]|None blocks: the retrieved blocks.
        :param int|None current_height: the daemon's chain height at request time.
        """
        ...
