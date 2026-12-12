from .serializable_struct import SerializableStruct


class MoneroMultisigInitResult(SerializableStruct):
    """
    Models the result of initializing a multisig wallet which results in the
    multisig wallet's address xor another multisig hex to share with
    participants to create the wallet.
    """

    address: str | None
    """The multisignature wallet address."""
    multisig_hex: str | None
    """The multisignature hex to share with other participants."""

    @staticmethod
    def deserialize(json: str) -> MoneroMultisigInitResult:
        """
        Deserialize a MoneroMultisigInitResult from a JSON string.

        :param str json: MoneroMultisigInitResult in JSON format.
        :returns MoneroMultisigInitResult: deserialized instance.
        :raises MoneroError: if `json` is not valid JSON. JSON of another shape is not checked.
        """
        ...

    def __init__(self, *, address: str | None = None, multisig_hex: str | None = None) -> None:
        """
        Initialize a Monero multisig init result. The attributes that are not given keep the values of an empty one.

        :param str|None address: the multisignature wallet address.
        :param str|None multisig_hex: the multisignature hex to share with other participants.
        """
        ...
