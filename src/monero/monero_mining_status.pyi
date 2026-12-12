from .serializable_struct import SerializableStruct


class MoneroMiningStatus(SerializableStruct):
    """Models a Monero daemon mining status."""

    address: str | None
    """Account address daemon is mining to. `None` if not mining."""
    is_active: bool | None
    """Indicates if mining is enabled."""
    is_background: bool | None
    """Indicates if mining is running in background."""
    num_threads: int | None
    """Number of running mining threads."""
    speed: int | None
    """Mining power in hashes per seconds."""

    @staticmethod
    def deserialize(json: str) -> MoneroMiningStatus:
        """
        Deserialize a MoneroMiningStatus from a JSON string.

        :param str json: MoneroMiningStatus in JSON format.
        :returns MoneroMiningStatus: deserialized instance.
        :raises MoneroError: if `json` is not valid JSON. JSON of another shape is not checked.
        """
        ...

    def __init__(
        self, *,
        is_active: bool | None = None,
        is_background: bool | None = None,
        address: str | None = None,
        speed: int | None = None,
        num_threads: int | None = None
    ) -> None:
        """
        Initialize a Monero mining status. The attributes that are not given keep the values of an empty one.

        :param bool|None is_active: indicates if mining is enabled.
        :param bool|None is_background: indicates if mining is running in background.
        :param str|None address: account address daemon is mining to. `None` if not mining.
        :param int|None speed: mining power in hashes per seconds.
        :param int|None num_threads: number of running mining threads.
        """
        ...
