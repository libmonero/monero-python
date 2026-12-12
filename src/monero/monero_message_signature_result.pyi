from .serializable_struct import SerializableStruct
from .monero_message_signature_type import MoneroMessageSignatureType


class MoneroMessageSignatureResult(SerializableStruct):
    """Models results from message verification."""

    is_good: bool
    """Indicates if the message verification was successful."""
    is_old: bool
    """Indicates if the message verification used old monero software."""
    signature_type: MoneroMessageSignatureType
    """Signature type used in the message verification."""
    version: int
    """Message signature version."""

    @staticmethod
    def deserialize(json: str) -> MoneroMessageSignatureResult:
        """
        Deserialize a MoneroMessageSignatureResult from a JSON string.

        :param str json: MoneroMessageSignatureResult in JSON format.
        :returns MoneroMessageSignatureResult: deserialized instance.
        :raises MoneroError: if `json` is not valid JSON. JSON of another shape is not checked.
        """
        ...

    def __init__(
        self, *,
        is_good: bool | None = None,
        version: int | None = None,
        is_old: bool | None = None,
        signature_type: MoneroMessageSignatureType | None = None
    ) -> None:
        """
        Initialize a Monero message signature result. The attributes that are not given keep the values of an empty one.

        :param bool|None is_good: indicates if the message verification was successful.
        :param int|None version: message signature version.
        :param bool|None is_old: indicates if the message verification used old monero software.
        :param MoneroMessageSignatureType|None signature_type: signature type used in the message verification.
        """
        ...
