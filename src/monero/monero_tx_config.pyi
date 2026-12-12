from .serializable_struct import SerializableStruct
from .monero_destination import MoneroDestination
from .monero_tx_priority import MoneroTxPriority


class MoneroTxConfig(SerializableStruct):
    """Configures a transaction to send, sweep, or create a payment URI."""

    account_index: int | None
    """Account index to send funds from."""
    address: str | None
    """Transaction address destination."""
    amount: int | None
    """Transaction amount."""
    below_amount: int | None
    """Ignore output amount below."""
    can_split: bool | None
    """Indicates if transaction can be split in multiple transactions."""
    destinations: list[MoneroDestination]
    """Transaction outgoing destinations."""
    fee: int | None
    """Transaction fee."""
    key_image: str | None
    """Use a particular key image as input for transaction."""
    note: str | None
    """Transaction note."""
    payment_id: str | None
    """Transaction payment id."""
    priority: MoneroTxPriority | None
    """Transaction priority."""
    recipient_name: str | None
    """Recipient name."""
    relay: bool | None
    """Indicates if transaction should be relayed (`True`) or not (`False`)."""
    ring_size: int | None
    """Transaction ring size"""
    subaddress_indices: list[int]
    """Account subaddresses indices to send funds from."""
    subtract_fee_from: list[int]
    """Subtract fee from outputs."""
    sweep_each_subaddress: bool | None
    """Sweep each wallet subaddress."""

    @staticmethod
    def deserialize(config_json: str) -> MoneroTxConfig:
        """
        Deserialize tx config from JSON string.

        :param str config_json: tx config in JSON format.
        :returns MoneroTxConfig: deserialized tx config.
        :raises MoneroError: if `config_json` is not valid JSON. JSON of another shape is not checked.
        """
        ...

    def __init__(self, config: MoneroTxConfig | None = None, *, address: str | None = None, amount: int | None = None, destinations: list[MoneroDestination] | None = None, subtract_fee_from: list[int] | None = None, payment_id: str | None = None, priority: MoneroTxPriority | None = None, ring_size: int | None = None, fee: int | None = None, account_index: int | None = None, subaddress_indices: list[int] | None = None, can_split: bool | None = None, relay: bool | None = None, note: str | None = None, recipient_name: str | None = None, below_amount: int | None = None, sweep_each_subaddress: bool | None = None, key_image: str | None = None) -> None:
        """
        Initialize a transaction configuration, empty or as a copy of another one. The attributes that are given replace those values.

        :param MoneroTxConfig|None config: the configuration to copy.
        :param str|None address: transaction address destination.
        :param int|None amount: transaction amount.
        :param list[MoneroDestination]|None destinations: transaction outgoing destinations.
        :param list[int]|None subtract_fee_from: subtract fee from outputs.
        :param str|None payment_id: transaction payment id.
        :param MoneroTxPriority|None priority: transaction priority.
        :param int|None ring_size: transaction ring size
        :param int|None fee: transaction fee.
        :param int|None account_index: account index to send funds from.
        :param list[int]|None subaddress_indices: account subaddresses indices to send funds from.
        :param bool|None can_split: indicates if transaction can be split in multiple transactions.
        :param bool|None relay: indicates if transaction should be relayed (`True`) or not (`False`).
        :param str|None note: transaction note.
        :param str|None recipient_name: recipient name.
        :param int|None below_amount: ignore output amount below.
        :param bool|None sweep_each_subaddress: sweep each wallet subaddress.
        :param str|None key_image: use a particular key image as input for transaction.
        """
        ...

    def copy(self) -> MoneroTxConfig:
        """
        Copy current tx config.

        :returns MoneroTxConfig: tx config copy.
        """
        ...

    def get_normalized_destinations(self) -> list[MoneroDestination]:
        """
        Get all destinations set in current tx config.

        :returns list[MoneroDestination]: normalized tx config destinations.
        """
        ...

    def set_address(self, address: str) -> None:
        """
        Set the address of a single-destination configuration.

        :param str address: the address to set for the single destination.
        """
        ...
