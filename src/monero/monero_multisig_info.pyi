from .serializable_struct import SerializableStruct


class MoneroMultisigInfo(SerializableStruct):
    """Models information about a multisig wallet."""

    is_multisig: bool
    """Indicates if the wallet is multisignature (`True`), or not (`False`)."""
    is_ready: bool
    """Indicates if the wallet is ready to support multisignature operations (`True`) or not (`False`)."""
    num_participants: int
    """Number of participants of the multisignature wallet."""
    threshold: int
    """Number of participants need in order to sign a transaction."""

    @staticmethod
    def deserialize(json: str) -> MoneroMultisigInfo:
        """
        Deserialize a MoneroMultisigInfo from a JSON string.

        :param str json: MoneroMultisigInfo in JSON format.
        :returns MoneroMultisigInfo: deserialized instance.
        :raises MoneroError: if `json` is not valid JSON. JSON of another shape is not checked.
        """
        ...

    def __init__(
        self, *,
        is_multisig: bool | None = None,
        is_ready: bool | None = None,
        threshold: int | None = None,
        num_participants: int | None = None
    ) -> None:
        """
        Initialize a Monero multisig info. The attributes that are not given keep the values of an empty one.

        :param bool|None is_multisig: indicates if the wallet is multisignature (`True`), or not (`False`).
        :param bool|None is_ready: indicates if the wallet is ready to support multisignature operations (`True`) or not (`False`).
        :param int|None threshold: number of participants need in order to sign a transaction.
        :param int|None num_participants: number of participants of the multisignature wallet.
        """
        ...
