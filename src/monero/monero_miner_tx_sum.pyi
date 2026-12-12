from .serializable_struct import SerializableStruct


class MoneroMinerTxSum(SerializableStruct):
    """Model for the sum of miner emissions and fees."""

    emission_sum_low: int | None
    """The new coins emitted in atomic-units. (Least significant 64 bits for 128 bit integer)"""
    emission_sum_high: int | None
    """The new coins emitted in atomic-units. (Most significant 64 bits for 128 bit integer)"""
    fee_sum_low: int | None
    """The sum of fees in atomic-units. (Least significant 64 bits for 128 bit integer)"""
    fee_sum_high: int | None
    """The sum of fees in atomic-units. (Most significant 64 bits for 128 bit integer)"""

    @staticmethod
    def deserialize(json: str) -> MoneroMinerTxSum:
        """
        Deserialize a MoneroMinerTxSum from a JSON string.

        :param str json: MoneroMinerTxSum in JSON format.
        :returns MoneroMinerTxSum: deserialized instance.
        :raises MoneroError: if `json` is not valid JSON. JSON of another shape is not checked.
        """
        ...

    def __init__(
        self, *,
        emission_sum_low: int | None = None,
        emission_sum_high: int | None = None,
        fee_sum_low: int | None = None,
        fee_sum_high: int | None = None
    ) -> None:
        """
        Initialize a Monero miner transaction sum. The attributes that are not given keep the values of an empty one.

        :param int|None emission_sum_low: the new coins emitted in atomic-units. (Least significant 64 bits for 128 bit integer)
        :param int|None emission_sum_high: the new coins emitted in atomic-units. (Most significant 64 bits for 128 bit integer)
        :param int|None fee_sum_low: the sum of fees in atomic-units. (Least significant 64 bits for 128 bit integer)
        :param int|None fee_sum_high: the sum of fees in atomic-units. (Most significant 64 bits for 128 bit integer)
        """
        ...
