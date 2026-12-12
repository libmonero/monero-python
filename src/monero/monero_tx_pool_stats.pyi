from .serializable_struct import SerializableStruct


class MoneroTxPoolStats(SerializableStruct):
    """Models transaction pool statistics."""

    bytes_max: int | None
    """Max transaction size in pool."""
    bytes_med: int | None
    """Median transaction size in pool."""
    bytes_min: int | None
    """Min transaction size in pool."""
    bytes_total: int | None
    """Total size of all transactions in pool."""
    fee_total: int | None
    """The sum of the fees for all transactions currently in the transaction pool atomic-units."""
    histo98pc: int | None
    """The time 98% of txes are `younger` than."""
    num10m: int | None
    """Number of transactions in pool for more than 10 minutes."""
    num_double_spends: int | None
    """Number of double spend transactions."""
    num_failing: int | None
    """Number of failing transactions."""
    num_not_relayed: int | None
    """Number of non-relayed transactions."""
    num_txs: int | None
    """Total number of transactions."""
    oldest_timestamp: int | None
    """Unix time of the oldest transaction in the pool."""
    histo: dict[int, int]
    """Txs histogram (key for bytes, value for txs)."""

    @staticmethod
    def deserialize(json: str) -> MoneroTxPoolStats:
        """
        Deserialize a MoneroTxPoolStats from a JSON string.

        :param str json: MoneroTxPoolStats in JSON format.
        :returns MoneroTxPoolStats: deserialized instance.
        :raises MoneroError: if `json` is not valid JSON. JSON of another shape is not checked.
        """
        ...

    def __init__(
        self, *,
        num_txs: int | None = None,
        num_not_relayed: int | None = None,
        num_failing: int | None = None,
        num_double_spends: int | None = None,
        num10m: int | None = None,
        fee_total: int | None = None,
        bytes_max: int | None = None,
        bytes_med: int | None = None,
        bytes_min: int | None = None,
        bytes_total: int | None = None,
        histo98pc: int | None = None,
        oldest_timestamp: int | None = None,
        histo: dict[int, int] | None = None
    ) -> None:
        """
        Initialize a Monero transaction pool stats. The attributes that are not given keep the values of an empty one.

        :param int|None num_txs: total number of transactions.
        :param int|None num_not_relayed: number of non-relayed transactions.
        :param int|None num_failing: number of failing transactions.
        :param int|None num_double_spends: number of double spend transactions.
        :param int|None num10m: number of transactions in pool for more than 10 minutes.
        :param int|None fee_total: the sum of the fees for all transactions currently in the transaction pool atomic-units.
        :param int|None bytes_max: max transaction size in pool.
        :param int|None bytes_med: median transaction size in pool.
        :param int|None bytes_min: min transaction size in pool.
        :param int|None bytes_total: total size of all transactions in pool.
        :param int|None histo98pc: the time 98% of txes are `younger` than.
        :param int|None oldest_timestamp: unix time of the oldest transaction in the pool.
        :param dict[int,int]|None histo: txs histogram (key for bytes, value for txs).
        """
        ...
