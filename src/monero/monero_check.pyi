from .serializable_struct import SerializableStruct


class MoneroCheck(SerializableStruct):
    """Base model for results from checking a transaction or reserve proof."""

    is_good: bool
    """Indicates if check was successful."""

    @staticmethod
    def deserialize(json: str) -> MoneroCheck:
        """
        Deserialize a MoneroCheck from a JSON string.

        :param str json: MoneroCheck in JSON format.
        :returns MoneroCheck: deserialized instance.
        :raises MoneroError: if `json` is not valid JSON. JSON of another shape is not checked.
        """
        ...

    def __init__(self, *, is_good: bool | None = None) -> None:
        """
        Initialize a Monero check. The attributes that are not given keep the values of an empty one.

        :param bool|None is_good: indicates if check was successful.
        """
        ...
