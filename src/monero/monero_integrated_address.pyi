from .serializable_struct import SerializableStruct


class MoneroIntegratedAddress(SerializableStruct):
    """Models a Monero integrated address."""

    integrated_address: str
    """The integrated address."""
    payment_id: str
    """The payment id related to this integrated address."""
    standard_address: str
    """The standard address related to this integrated address."""

    @staticmethod
    def deserialize(json: str) -> MoneroIntegratedAddress:
        """
        Deserialize a MoneroIntegratedAddress from a JSON string.

        :param str json: MoneroIntegratedAddress in JSON format.
        :returns MoneroIntegratedAddress: deserialized instance.
        :raises MoneroError: if `json` is not valid JSON. JSON of another shape is not checked.
        """
        ...

    def __init__(self, *, standard_address: str | None = None, payment_id: str | None = None, integrated_address: str | None = None) -> None:
        """
        Initialize a Monero integrated address. The attributes that are not given keep the values of an empty one.

        :param str|None standard_address: the standard address related to this integrated address.
        :param str|None payment_id: the payment id related to this integrated address.
        :param str|None integrated_address: the integrated address.
        """
        ...
