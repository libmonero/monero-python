from .serializable_struct import SerializableStruct


class MoneroMultisigSignResult(SerializableStruct):
    """Models the result of signing multisig tx hex."""

    signed_multisig_tx_hex: str | None
    """Multisig transaction in hex format."""
    tx_hashes: list[str]
    """List of transaction hash."""

    @staticmethod
    def deserialize(json: str) -> MoneroMultisigSignResult:
        """
        Deserialize a MoneroMultisigSignResult from a JSON string.

        :param str json: MoneroMultisigSignResult in JSON format.
        :returns MoneroMultisigSignResult: deserialized instance.
        :raises MoneroError: if `json` is not valid JSON. JSON of another shape is not checked.
        """
        ...

    def __init__(self, *, signed_multisig_tx_hex: str | None = None, tx_hashes: list[str] | None = None) -> None:
        """
        Initialize a Monero multisig sign result. The attributes that are not given keep the values of an empty one.

        :param str|None signed_multisig_tx_hex: multisig transaction in hex format.
        :param list[str]|None tx_hashes: list of transaction hash.
        """
        ...
