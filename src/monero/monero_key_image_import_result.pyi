from .serializable_struct import SerializableStruct


class MoneroKeyImageImportResult(SerializableStruct):
    """Models results from importing key images."""

    height: int | None
    """Height at which the last key image was imported. Can be `0` if blockchain height is not known."""
    spent_amount: int | None
    """Amount (in atomic-units) spent from those key images."""
    unspent_amount: int | None
    """Amount (in atomic-units) still available from those key images."""

    @staticmethod
    def deserialize(json: str) -> MoneroKeyImageImportResult:
        """
        Deserialize a MoneroKeyImageImportResult from a JSON string.

        :param str json: MoneroKeyImageImportResult in JSON format.
        :returns MoneroKeyImageImportResult: deserialized instance.
        :raises MoneroError: if `json` is not valid JSON. JSON of another shape is not checked.
        """
        ...

    def __init__(self, *, height: int | None = None, spent_amount: int | None = None, unspent_amount: int | None = None) -> None:
        """
        Initialize a Monero key image import result. The attributes that are not given keep the values of an empty one.

        :param int|None height: height at which the last key image was imported. Can be `0` if blockchain height is not known.
        :param int|None spent_amount: amount (in atomic-units) spent from those key images.
        :param int|None unspent_amount: amount (in atomic-units) still available from those key images.
        """
        ...
