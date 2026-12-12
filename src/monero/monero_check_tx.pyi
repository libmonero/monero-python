from typing_extensions import override

from .monero_check import MoneroCheck


class MoneroCheckTx(MoneroCheck):
    """Models the results from checking a transaction key."""

    in_tx_pool: bool | None
    """States if the transaction is in pool (`True`) or included in a block (`False`)"""
    num_confirmations: int | None
    """Transaction network confirmations."""
    received_amount: int | None
    """Amount received in the transaction."""

    @override
    @staticmethod
    def deserialize(json: str) -> MoneroCheckTx:
        """
        Deserialize a MoneroCheckTx from a JSON string.

        :param str json: MoneroCheckTx in JSON format.
        :returns MoneroCheckTx: deserialized instance.
        :raises MoneroError: if `json` is not valid JSON. JSON of another shape is not checked.
        """
        ...

    def __init__(
        self, *,
        is_good: bool | None = None,
        in_tx_pool: bool | None = None,
        num_confirmations: int | None = None,
        received_amount: int | None = None
    ) -> None:
        """
        Initialize a Monero check transaction. The attributes that are not given keep the values of an empty one.

        :param bool|None is_good: indicates if check was successful.
        :param bool|None in_tx_pool: states if the transaction is in pool (`True`) or included in a block (`False`)
        :param int|None num_confirmations: transaction network confirmations.
        :param int|None received_amount: amount received in the transaction.
        """
        ...
