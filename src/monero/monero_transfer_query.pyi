from typing_extensions import override

from .monero_transfer import MoneroTransfer
from .monero_destination import MoneroDestination
from .monero_tx_query import MoneroTxQuery


class MoneroTransferQuery(MoneroTransfer):
    """
    Configures a query to retrieve transfers.

    All transfers are returned except those that do not meet the criteria defined in this query.
    """

    address: str | None
    """Select transfers involving particular address. Empty for all."""
    addresses: list[str]
    """Select transfers involving particular addresses. Empty for all."""
    destinations: list[MoneroDestination]
    """Select transfers involving particular destinations. Empty for all."""
    has_destinations: bool | None
    """Filter transfers with or without destinations. `None` for all."""
    incoming: bool | None
    """Filter incoming or outgoing transfers. `None` for all."""
    outgoing: bool | None
    """Filter incoming or outgoing transfers. `None` for all."""
    subaddress_index: int | None
    """Filter by subaddress index. `None` for all."""
    subaddress_indices: list[int]
    """Select transfers involving particular subaddresses. Empty for all."""
    tx_query: MoneroTxQuery | None
    """Related transaction query."""

    @staticmethod
    def deserialize_from_block(transfer_query_json: str) -> MoneroTransferQuery:
        """
        Deserialize transfer query from json block.

        :param str transfer_query_json: json block with serialized transfer query.
        :returns MoneroTransferQuery: deserialized transfer query.
        :raises MoneroError: if `transfer_query_json` is not valid JSON.
        """
        ...

    @staticmethod
    def deserialize(json: str) -> MoneroTransferQuery:
        """
        Deserialize a MoneroTransferQuery from a JSON string.

        :param str json: MoneroTransferQuery in JSON format.
        :returns MoneroTransferQuery: deserialized instance.
        :raises MoneroError: if `json` is not valid JSON. JSON of another shape is not checked.
        """
        ...

    @staticmethod
    def is_contextual(query: MoneroTransferQuery) -> bool:
        """
        Indicate if a transfer query needs the context of the other transfers, inputs or outputs of the tx to be fulfilled: its tx query
        has `is_incoming` or `is_outgoing` set, or an `input_query` or an `output_query`.

        :param MoneroTransferQuery query: the query to check.
        :returns bool: `True` if the query needs that context, `False` if it does not or if it has no tx query.
        """
        ...

    def __init__(
        self, *,
        account_index: int | None = None,
        amount: int | None = None,
        incoming: bool | None = None,
        address: str | None = None,
        addresses: list[str] | None = None,
        subaddress_index: int | None = None,
        subaddress_indices: list[int] | None = None,
        destinations: list[MoneroDestination] | None = None,
        has_destinations: bool | None = None,
        outgoing: bool | None = None,
        tx_query: MoneroTxQuery | None = None
    ) -> None:
        """
        Initialize a Monero transfer query. The attributes that are not given keep the values of an empty one.

        :param int|None account_index: index of the account related to this transfer.
        :param int|None amount: transfer amount in atomic-units.
        :param bool|None incoming: filter incoming or outgoing transfers. `None` for all.
        :param str|None address: select transfers involving particular address. Empty for all.
        :param list[str]|None addresses: select transfers involving particular addresses. Empty for all.
        :param int|None subaddress_index: filter by subaddress index. `None` for all.
        :param list[int]|None subaddress_indices: select transfers involving particular subaddresses. Empty for all.
        :param list[MoneroDestination]|None destinations: select transfers involving particular destinations. Empty for all.
        :param bool|None has_destinations: filter transfers with or without destinations. `None` for all.
        :param bool|None outgoing: filter incoming or outgoing transfers. `None` for all.
        :param MoneroTxQuery|None tx_query: related transaction query.
        """
        ...

    @override
    def copy(self) -> MoneroTransferQuery:
        """
        Copy current transfer query.

        :returns MoneroTransferQuery: transfer query copy.
        """
        ...

    def meets_criteria(self, transfer: MoneroTransfer, query_parent: bool = True) -> bool:
        """
        Check if transfer meets all the criteria defined in this query.

        :param MoneroTransfer transfer: transfer to check if meets criteria.
        :param bool query_parent: query parent tx query (default `True`).
        :returns bool: `True` if `transfer` meets all criteria defined in this query, `False` otherwise.
        :raises MoneroError: if `transfer` is neither a MoneroIncomingTransfer nor a MoneroOutgoingTransfer.
        """
        ...
