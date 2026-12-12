from typing_extensions import override

from .monero_check import MoneroCheck


class MoneroCheckReserve(MoneroCheck):
    """Models the results from checking a reserve proof."""

    total_amount: int | None
    """The reserve total amount."""
    unconfirmed_spent_amount: int | None
    """The reserve unconfirmed spent amount."""

    @override
    @staticmethod
    def deserialize(json: str) -> MoneroCheckReserve:
        """
        Deserialize a MoneroCheckReserve from a JSON string.

        :param str json: MoneroCheckReserve in JSON format.
        :returns MoneroCheckReserve: deserialized instance.
        :raises MoneroError: if `json` is not valid JSON. JSON of another shape is not checked.
        """
        ...

    def __init__(self, *, is_good: bool | None = None, total_amount: int | None = None, unconfirmed_spent_amount: int | None = None) -> None:
        """
        Initialize a Monero check reserve. The attributes that are not given keep the values of an empty one.

        :param bool|None is_good: indicates if check was successful.
        :param int|None total_amount: the reserve total amount.
        :param int|None unconfirmed_spent_amount: the reserve unconfirmed spent amount.
        """
        ...
