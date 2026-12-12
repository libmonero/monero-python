from typing_extensions import override

from .monero_transfer import MoneroTransfer


class MoneroIncomingTransfer(MoneroTransfer):
    """Models an incoming transfer of funds to the wallet."""

    address: str | None
    """The address that received funds within this transfer."""
    num_suggested_confirmations: int | None
    """The number of suggested confirmations before moving funds."""
    subaddress_index: int | None
    """The subaddress index that received funds within this transfer."""

    @staticmethod
    def deserialize(json: str) -> MoneroIncomingTransfer:
        """
        Deserialize a MoneroIncomingTransfer from a JSON string.

        :param str json: MoneroIncomingTransfer in JSON format.
        :returns MoneroIncomingTransfer: deserialized instance.
        :raises MoneroError: if `json` is not valid JSON. JSON of another shape is not checked.
        """
        ...

    def __init__(
        self, *,
        account_index: int | None = None,
        amount: int | None = None,
        address: str | None = None,
        subaddress_index: int | None = None,
        num_suggested_confirmations: int | None = None
    ) -> None:
        """
        Initialize a Monero incoming transfer. The attributes that are not given keep the values of an empty one.

        :param int|None account_index: index of the account related to this transfer.
        :param int|None amount: transfer amount in atomic-units.
        :param str|None address: the address that received funds within this transfer.
        :param int|None subaddress_index: the subaddress index that received funds within this transfer.
        :param int|None num_suggested_confirmations: the number of suggested confirmations before moving funds.
        """
        ...

    @override
    def copy(self) -> MoneroIncomingTransfer:
        """
        Copy current incoming transfer.

        :returns MoneroIncomingTransfer: incoming transfer copy.
        """
        ...

    def merge(self, other: MoneroIncomingTransfer) -> None: # type: ignore[override]
        """
        Merge current incoming transfer with another one.

        :param MoneroIncomingTransfer other: other incoming transfer to merge with.
        :raises MoneroError: if the two objects disagree on a value that must be the same, for instance two transactions with different hashes.
        """
        ...

    def __lt__(self, other: MoneroIncomingTransfer) -> bool:
        """
        Compare this incoming transfer to another by ascending tx height,
        then account index, then subaddress index (see `IncomingTransferComparator`).

        :param MoneroIncomingTransfer other: transfer to compare against.

        :returns bool: `True` if this transfer sorts before `other`.
        :raises MoneroError: if a transfer has no tx to compare by height, or the account or subaddress index that the comparison needs.
        """
        ...
