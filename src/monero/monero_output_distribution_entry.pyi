from .serializable_struct import SerializableStruct


class MoneroOutputDistributionEntry(SerializableStruct):
    """Models a Monero output distribution entry."""

    amount: int | None
    """Output amount in atomic-units."""
    base: int | None
    """The total number of outputs of `amount` in the chain before, not including, the block at `start_height`."""
    distribution: list[int]
    """
    Per-block counts of outputs of `amount` starting at `start_height`: element `i` is the number
    created in block `start_height + i`, or the running total up to that block when the distribution
    was requested as cumulative. Wallets use this to weight decoy selection by output age.
    """
    start_height: int | None
    """
    Not necessarily equal to the `start_height` parameter, especially for `amount = 0` where it will
    be no less than the height of the v4 hard fork.
    """

    @staticmethod
    def deserialize(json: str) -> MoneroOutputDistributionEntry:
        """
        Deserialize a MoneroOutputDistributionEntry from a JSON string.

        :param str json: MoneroOutputDistributionEntry in JSON format.
        :returns MoneroOutputDistributionEntry: deserialized instance.
        :raises MoneroError: if `json` is not valid JSON. JSON of another shape is not checked.
        """
        ...

    def __init__(self, *, amount: int | None = None, base: int | None = None, distribution: list[int] | None = None, start_height: int | None = None) -> None:
        """
        Initialize a Monero output distribution entry. The attributes that are not given keep the values of an empty one.

        :param int|None amount: output amount in atomic-units.
        :param int|None base: the total number of outputs of `amount` in the chain before, not including, the block at `start_height`.
        :param list[int]|None distribution: per-block counts of outputs of `amount` starting at `start_height`: element `i` is the number created in block `start_height + i`, or the running total up to that block when the distribution was requested as cumulative. Wallets use this to weight decoy selection by output age.
        :param int|None start_height: not necessarily equal to the `start_height` parameter, especially for `amount = 0` where it will be no less than the height of the v4 hard fork.
        """
        ...
