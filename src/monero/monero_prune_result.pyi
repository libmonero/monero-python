from .serializable_struct import SerializableStruct


class MoneroPruneResult(SerializableStruct):
    """Models the result of pruning the blockchain."""

    is_pruned: bool | None
    """Indicates if blockchain is pruned."""
    pruning_seed: int | None
    """Block height at which pruning began."""

    @staticmethod
    def deserialize(json: str) -> MoneroPruneResult:
        """
        Deserialize a MoneroPruneResult from a JSON string.

        :param str json: MoneroPruneResult in JSON format.
        :returns MoneroPruneResult: deserialized instance.
        :raises MoneroError: if `json` is not valid JSON. JSON of another shape is not checked.
        """
        ...

    def __init__(self, *, is_pruned: bool | None = None, pruning_seed: int | None = None) -> None:
        """
        Initialize a Monero prune result. The attributes that are not given keep the values of an empty one.

        :param bool|None is_pruned: indicates if blockchain is pruned.
        :param int|None pruning_seed: block height at which pruning began.
        """
        ...
