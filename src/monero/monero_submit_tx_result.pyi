from typing_extensions import override

from .monero_rpc_payment_info import MoneroRpcPaymentInfo


class MoneroSubmitTxResult(MoneroRpcPaymentInfo):
    """Models the result from submitting a tx to a daemon."""

    has_invalid_input: bool | None
    """Indicates if the transaction has an invalid input."""
    has_invalid_output: bool | None
    """Indicates if the transaction has an invalid output."""
    has_too_few_outputs: bool | None
    """Indicates if the transaction has too few outputs."""
    is_double_spend: bool | None
    """Indicates if the transaction is double spend."""
    is_fee_too_low: bool | None
    """Indicates if the transaction fee is too low."""
    is_good: bool | None
    """Indicates if the submission of the transaction was successful."""
    is_mixin_too_low: bool | None
    """Indicates if the transaction mixin count is too low."""
    is_nonzero_unlock_time: bool | None
    """Indicates if the transaction was rejected for carrying a non-zero per-transaction unlock time, which the daemon no longer accepts into the pool."""
    is_overspend: bool | None
    """Indicates if the transaction uses more money than available"""
    is_relayed: bool | None
    """Indicates if the transaction has been relayed."""
    is_too_big: bool | None
    """Indicates if the transaction size is too big."""
    is_tx_extra_too_big: bool | None
    """Indicates if the transaction extra size is too big."""
    reason: str | None
    """Additional information. Currently empty or `Not relayed` if transaction was accepted but not relayed."""
    sanity_check_failed: bool | None
    """Indicates if the transaction sanity check has failed."""

    @override
    @staticmethod
    def deserialize(json: str) -> MoneroSubmitTxResult:
        """
        Deserialize a MoneroSubmitTxResult from a JSON string.

        :param str json: MoneroSubmitTxResult in JSON format.
        :returns MoneroSubmitTxResult: deserialized instance.
        :raises MoneroError: if `json` is not valid JSON. JSON of another shape is not checked.
        """
        ...

    def __init__(
        self, *,
        credits: int | None = None,
        top_block_hash: str | None = None,
        is_good: bool | None = None,
        is_relayed: bool | None = None,
        is_double_spend: bool | None = None,
        is_fee_too_low: bool | None = None,
        is_mixin_too_low: bool | None = None,
        has_invalid_input: bool | None = None,
        has_invalid_output: bool | None = None,
        has_too_few_outputs: bool | None = None,
        is_overspend: bool | None = None,
        is_too_big: bool | None = None,
        sanity_check_failed: bool | None = None,
        reason: str | None = None,
        is_tx_extra_too_big: bool | None = None,
        is_nonzero_unlock_time: bool | None = None
    ) -> None:
        """
        Initialize a Monero submit transaction result. The attributes that are not given keep the values of an empty one.

        :param int|None credits: if payment for RPC is enabled, the number of credits available to the requesting client. Otherwise, 0.
        :param str|None top_block_hash: if payment for RPC is enabled, the hash of the highest block in the chain. Otherwise, `None`.
        :param bool|None is_good: indicates if the submission of the transaction was successful.
        :param bool|None is_relayed: indicates if the transaction has been relayed.
        :param bool|None is_double_spend: indicates if the transaction is double spend.
        :param bool|None is_fee_too_low: indicates if the transaction fee is too low.
        :param bool|None is_mixin_too_low: indicates if the transaction mixin count is too low.
        :param bool|None has_invalid_input: indicates if the transaction has an invalid input.
        :param bool|None has_invalid_output: indicates if the transaction has an invalid output.
        :param bool|None has_too_few_outputs: indicates if the transaction has too few outputs.
        :param bool|None is_overspend: indicates if the transaction uses more money than available
        :param bool|None is_too_big: indicates if the transaction size is too big.
        :param bool|None sanity_check_failed: indicates if the transaction sanity check has failed.
        :param str|None reason: additional information. Currently empty or `Not relayed` if transaction was accepted but not relayed.
        :param bool|None is_tx_extra_too_big: indicates if the transaction extra size is too big.
        :param bool|None is_nonzero_unlock_time: indicates if the transaction was rejected for carrying a non-zero per-transaction unlock time, which the daemon no longer accepts into the pool.
        """
        ...
