from typing_extensions import override

from .monero_rpc_payment_info import MoneroRpcPaymentInfo
from .monero_auxiliary_pow import MoneroAuxiliaryPow


class MoneroAddAuxiliaryPowResult(MoneroRpcPaymentInfo):
    """Models the result of adding auxiliary proof-of-work to a block template for merge mining."""

    block_template_blob: str | None
    """The updated block template blob."""
    block_hashing_blob: str | None
    """The updated block hashing blob."""
    merkle_root: str | None
    """The Merkle root committing to the auxiliary blocks."""
    merkle_tree_depth: int | None
    """The depth of the auxiliary Merkle tree."""
    aux_pow: list[MoneroAuxiliaryPow]
    """The (possibly reordered) auxiliary proof-of-work entries."""

    @override
    @staticmethod
    def deserialize(json: str) -> MoneroAddAuxiliaryPowResult:
        """
        Deserialize a MoneroAddAuxiliaryPowResult from a JSON string.

        :param str json: MoneroAddAuxiliaryPowResult in JSON format.
        :returns MoneroAddAuxiliaryPowResult: deserialized instance.
        :raises MoneroError: if `json` is not valid JSON. JSON of another shape is not checked.
        """
        ...

    def __init__(
        self, *,
        credits: int | None = None,
        top_block_hash: str | None = None,
        block_template_blob: str | None = None,
        block_hashing_blob: str | None = None,
        merkle_root: str | None = None,
        merkle_tree_depth: int | None = None,
        aux_pow: list[MoneroAuxiliaryPow] | None = None
    ) -> None:
        """
        Initialize a Monero add auxiliary pow result. The attributes that are not given keep the values of an empty one.

        :param int|None credits: if payment for RPC is enabled, the number of credits available to the requesting client. Otherwise, 0.
        :param str|None top_block_hash: if payment for RPC is enabled, the hash of the highest block in the chain. Otherwise, `None`.
        :param str|None block_template_blob: the updated block template blob.
        :param str|None block_hashing_blob: the updated block hashing blob.
        :param str|None merkle_root: the Merkle root committing to the auxiliary blocks.
        :param int|None merkle_tree_depth: the depth of the auxiliary Merkle tree.
        :param list[MoneroAuxiliaryPow]|None aux_pow: the (possibly reordered) auxiliary proof-of-work entries.
        """
        ...
