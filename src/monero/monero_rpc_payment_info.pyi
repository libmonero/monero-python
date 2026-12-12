from .serializable_struct import SerializableStruct


class MoneroRpcPaymentInfo(SerializableStruct):
    """Models a Monero RPC payment information."""

    credits: int | None
    """If payment for RPC is enabled, the number of credits available to the requesting client. Otherwise, 0."""

    top_block_hash: str | None
    """If payment for RPC is enabled, the hash of the highest block in the chain. Otherwise, `None`."""

    def __init__(self, *, credits: int | None = None, top_block_hash: str | None = None) -> None:
        """
        Initialize a Monero RPC payment info. The attributes that are not given keep the values of an empty one.

        :param int|None credits: if payment for RPC is enabled, the number of credits available to the requesting client. Otherwise, 0.
        :param str|None top_block_hash: if payment for RPC is enabled, the hash of the highest block in the chain. Otherwise, `None`.
        """
        ...

    @staticmethod
    def deserialize(json: str) -> MoneroRpcPaymentInfo:
        """
        Deserialize a MoneroRpcPaymentInfo from a JSON string.

        :param str json: MoneroRpcPaymentInfo in JSON format.
        :returns MoneroRpcPaymentInfo: deserialized instance.
        :raises MoneroError: if `json` is not valid JSON. JSON of another shape is not checked.
        """
        ...
