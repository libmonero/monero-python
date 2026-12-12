from .serializable_struct import SerializableStruct


class MoneroBan(SerializableStruct):
    """Model a Monero banhammer."""

    host: str | None
    """Host ban."""
    ip: int | None
    """IP ban."""
    is_banned: bool | None
    """Indicates if ban on the `host` is active (`True`) or not (`False`)."""
    seconds: int | None
    """Indicates the duration of the ban in seconds."""

    @staticmethod
    def deserialize(json: str) -> MoneroBan:
        """
        Deserialize a MoneroBan from a JSON string.

        :param str json: MoneroBan in JSON format.
        :returns MoneroBan: deserialized instance.
        :raises MoneroError: if `json` is not valid JSON. JSON of another shape is not checked.
        """
        ...

    def __init__(self, *, host: str | None = None, ip: int | None = None, is_banned: bool | None = None, seconds: int | None = None) -> None:
        """
        Initialize a Monero ban. The attributes that are not given keep the values of an empty one.

        :param str|None host: host ban.
        :param int|None ip: IP ban.
        :param bool|None is_banned: indicates if ban on the `host` is active (`True`) or not (`False`).
        :param int|None seconds: indicates the duration of the ban in seconds.
        """
        ...
