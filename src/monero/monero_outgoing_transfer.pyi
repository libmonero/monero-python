from typing_extensions import override

from .monero_transfer import MoneroTransfer
from .monero_destination import MoneroDestination


class MoneroOutgoingTransfer(MoneroTransfer):
    """Models an outgoing transfer of funds from the wallet."""

    addresses: list[str]
    """Addresses from which the transfer originated."""
    destinations: list[MoneroDestination]
    """Outgoing transfer destinations."""
    subaddress_indices: list[int]
    """Subaddresses from which the transfer originated."""

    @staticmethod
    def deserialize(json: str) -> MoneroOutgoingTransfer:
        """
        Deserialize a MoneroOutgoingTransfer from a JSON string.

        :param str json: MoneroOutgoingTransfer in JSON format.
        :returns MoneroOutgoingTransfer: deserialized instance.
        :raises MoneroError: if `json` is not valid JSON. JSON of another shape is not checked.
        """
        ...

    def __init__(
        self, *,
        account_index: int | None = None,
        amount: int | None = None,
        subaddress_indices: list[int] | None = None,
        addresses: list[str] | None = None,
        destinations: list[MoneroDestination] | None = None
    ) -> None:
        """
        Initialize a Monero outgoing transfer. The attributes that are not given keep the values of an empty one.

        :param int|None account_index: index of the account related to this transfer.
        :param int|None amount: transfer amount in atomic-units.
        :param list[int]|None subaddress_indices: subaddresses from which the transfer originated.
        :param list[str]|None addresses: addresses from which the transfer originated.
        :param list[MoneroDestination]|None destinations: outgoing transfer destinations.
        """
        ...

    @override
    def copy(self) -> MoneroOutgoingTransfer:
        """
        Copy current outgoing transfer.

        :returns MoneroOutgoingTransfer: outgoing transfer copy.
        """
        ...

    def merge(self, other: MoneroOutgoingTransfer) -> None: # type: ignore[override]
        """
        Merge current outgoing transfer with another one.

        :param MoneroOutgoingTransfer other: other outgoing transfer to merge with.
        :raises MoneroError: if the two objects disagree on a value that must be the same, for instance two transactions with different hashes.
        """
        ...
