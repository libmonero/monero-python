from .serializable_struct import SerializableStruct


class MoneroConnectionSpan(SerializableStruct):
    """Monero daemon connection span."""

    connection_id: str | None
    """Id of the P2P connection this span of blocks was (or is being) downloaded over."""
    num_blocks: int | None
    """Number of blocks in this span."""
    rate: int | None
    """Download rate for this span, in bytes per second."""
    remote_address: str | None
    """Peer address the node is downloading (or has downloaded) than span from."""
    size: int | None
    """Total number of bytes in that span's blocks (including txes)."""
    speed: int | None
    """Relative speed of this connection as a percentage (0-100) of the fastest peer currently downloading blocks."""
    start_height: int | None
    """Block height of the first block in that span."""

    @staticmethod
    def deserialize(json: str) -> MoneroConnectionSpan:
        """
        Deserialize a MoneroConnectionSpan from a JSON string.

        :param str json: MoneroConnectionSpan in JSON format.
        :returns MoneroConnectionSpan: deserialized instance.
        :raises MoneroError: if `json` is not valid JSON. JSON of another shape is not checked.
        """
        ...

    def __init__(
        self, *,
        connection_id: str | None = None,
        num_blocks: int | None = None,
        remote_address: str | None = None,
        rate: int | None = None,
        speed: int | None = None,
        size: int | None = None,
        start_height: int | None = None
    ) -> None:
        """
        Initialize a Monero connection span. The attributes that are not given keep the values of an empty one.

        :param str|None connection_id: id of the P2P connection this span of blocks was (or is being) downloaded over.
        :param int|None num_blocks: number of blocks in this span.
        :param str|None remote_address: peer address the node is downloading (or has downloaded) than span from.
        :param int|None rate: download rate for this span, in bytes per second.
        :param int|None speed: relative speed of this connection as a percentage (0-100) of the fastest peer currently downloading blocks.
        :param int|None size: total number of bytes in that span's blocks (including txes).
        :param int|None start_height: block height of the first block in that span.
        """
        ...
