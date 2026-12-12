from .serializable_struct import SerializableStruct


class MoneroOutputHistogramEntry(SerializableStruct):
    """Models a Monero output histogram entry."""

    amount: int | None
    """Output amount in atomic-units."""
    num_instances: int | None
    """Number of outputs."""
    recent_instances: int | None
    """Number of recent outputs."""
    unlocked_instances: int | None
    """Number of unlocked outputs."""

    @staticmethod
    def deserialize(json: str) -> MoneroOutputHistogramEntry:
        """
        Deserialize a MoneroOutputHistogramEntry from a JSON string.

        :param str json: MoneroOutputHistogramEntry in JSON format.
        :returns MoneroOutputHistogramEntry: deserialized instance.
        :raises MoneroError: if `json` is not valid JSON. JSON of another shape is not checked.
        """
        ...

    def __init__(
        self, *,
        amount: int | None = None,
        num_instances: int | None = None,
        unlocked_instances: int | None = None,
        recent_instances: int | None = None
    ) -> None:
        """
        Initialize a Monero output histogram entry. The attributes that are not given keep the values of an empty one.

        :param int|None amount: output amount in atomic-units.
        :param int|None num_instances: number of outputs.
        :param int|None unlocked_instances: number of unlocked outputs.
        :param int|None recent_instances: number of recent outputs.
        """
        ...
