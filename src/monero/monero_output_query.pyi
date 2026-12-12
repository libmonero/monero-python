from typing_extensions import override

from .monero_output_wallet import MoneroOutputWallet
from .monero_tx_query import MoneroTxQuery
from .monero_key_image import MoneroKeyImage


class MoneroOutputQuery(MoneroOutputWallet):
    """
    Configures a query to retrieve wallet outputs (i.e. outputs that the wallet has or had the
    ability to spend).

    All outputs are returned except those that do not meet the criteria defined in this query.
    """

    max_amount: int | None
    """Filter outputs above this amount."""
    min_amount: int | None
    """Filter outputs below this amount."""
    subaddress_indices: list[int]
    """Subaddress indices to select (empty for all)."""

    @property
    def tx_query(self) -> MoneroTxQuery | None:
        """Related transaction query."""
        ...

    @staticmethod
    def deserialize_from_block(output_query_json: str) -> MoneroOutputQuery:
        """
        Deserialize output query from block.

        :param str output_query_json: json query block.
        :returns MoneroOutputQuery: deserialized output query.
        :raises MoneroError: if `output_query_json` is not valid JSON.
        """
        ...

    @override
    @staticmethod
    def deserialize(json: str) -> MoneroOutputQuery:
        """
        Deserialize a MoneroOutputQuery from a JSON string.

        :param str json: MoneroOutputQuery in JSON format.
        :returns MoneroOutputQuery: deserialized instance.
        :raises MoneroError: if `json` is not valid JSON. JSON of another shape is not checked.
        """
        ...

    @staticmethod
    def is_contextual(query: MoneroOutputQuery) -> bool:
        """
        Indicate if an output query needs the context of the transfers of the tx to be fulfilled: its tx query has `is_incoming` or
        `is_outgoing` set, or a `transfer_query`.

        :param MoneroOutputQuery query: the query to check.
        :returns bool: `True` if the query needs that context, `False` if it does not or if it has no tx query.
        """
        ...

    def __init__(
        self, *,
        key_image: MoneroKeyImage | None = None,
        amount: int | None = None,
        index: int | None = None,
        stealth_public_key: str | None = None,
        mask: str | None = None,
        ring_output_indices: list[int] | None = None,
        account_index: int | None = None,
        subaddress_index: int | None = None,
        is_spent: bool | None = None,
        is_frozen: bool | None = None,
        subaddress_indices: list[int] | None = None,
        min_amount: int | None = None,
        max_amount: int | None = None
    ) -> None:
        """
        Initialize a Monero output query. The attributes that are not given keep the values of an empty one.

        :param MoneroKeyImage|None key_image: the key image of the output.
        :param int|None amount: output amount in atomic-units.
        :param int|None index: output index.
        :param str|None stealth_public_key: the public key of the output.
        :param str|None mask: the output commitment mask (pseudo-out blinding factor) as a hex string.
        :param list[int]|None ring_output_indices: indices of ring outputs.
        :param int|None account_index: the index of the account that owns this output.
        :param int|None subaddress_index: the index of the subaddress that owns this output.
        :param bool|None is_spent: indicates if the output is spent (`True`) or not (`False`).
        :param bool|None is_frozen: indicates if the output is frozen (`True`) or not (`False`).
        :param list[int]|None subaddress_indices: subaddress indices to select (empty for all).
        :param int|None min_amount: filter outputs below this amount.
        :param int|None max_amount: filter outputs above this amount.
        """
        ...

    @override
    def copy(self) -> MoneroOutputQuery:
        """
        Copy current output query.

        :returns MoneroOutputQuery: output query copy.
        """
        ...

    def set_tx_query(self, tx_query: MoneroTxQuery | None, output_query: bool) -> None:
        """
        Set related transaction query.

        This method sets query references constitutively.

        :param MoneroTxQuery|None tx_query: Tx query to set.
        :param bool output_query: If `True` sets outputs query in `tx_query`, otherwise inputs query.
        """

    def meets_criteria(self, output: MoneroOutputWallet, query_parent: bool = True) -> bool:
        """
        Indicates if the output meets all the criteria defined within this query.

        :param MoneroOutputWallet output: Output to check.
        :param bool query_parent: Query also parent.
        :returns bool: `True` if `output` meets all the criteria defined in this query, `False` otherwise.
        """
        ...
