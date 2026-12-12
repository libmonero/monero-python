from .serializable_struct import SerializableStruct


class MoneroFeeEstimate(SerializableStruct):
    """Models a Monero fee estimate."""

    fee: int | None
    """Amount of fees estimated per byte in atomic-units."""
    fees: list[int]
    """Represents the base fees at different priorities `[slow, normal, fast, fastest]`."""
    quantization_mask: int | None
    """Final fee should be rounded up to an even multiple of this value."""

    @staticmethod
    def deserialize(json: str) -> MoneroFeeEstimate:
        """
        Deserialize a MoneroFeeEstimate from a JSON string.

        :param str json: MoneroFeeEstimate in JSON format.
        :returns MoneroFeeEstimate: deserialized instance.
        :raises MoneroError: if `json` is not valid JSON. JSON of another shape is not checked.
        """
        ...

    def __init__(self, *, fee: int | None = None, fees: list[int] | None = None, quantization_mask: int | None = None) -> None:
        """
        Initialize a Monero fee estimate. The attributes that are not given keep the values of an empty one.

        :param int|None fee: amount of fees estimated per byte in atomic-units.
        :param list[int]|None fees: represents the base fees at different priorities `[slow, normal, fast, fastest]`.
        :param int|None quantization_mask: final fee should be rounded up to an even multiple of this value.
        """
        ...
