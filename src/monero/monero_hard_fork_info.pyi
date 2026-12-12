from typing_extensions import override

from .monero_rpc_payment_info import MoneroRpcPaymentInfo


class MoneroHardForkInfo(MoneroRpcPaymentInfo):
    """Models a Monero look up information regarding hard fork voting and readiness."""

    earliest_height: int | None
    """Block height at which hard fork would be enabled if voted in."""
    is_enabled: bool | None
    """Tells if hard fork is enforced."""
    num_votes: int | None
    """Number of votes towards hard fork."""
    state: int | None
    """
    Current hard fork state.
    `0` (There is likely a hard fork), `1` (An update is needed to fork properly), or `2` (Everything looks good).
    """
    threshold: int | None
    """Minimum percent of votes to trigger hard fork. Default is 80."""
    version: int | None
    """The major block version for the fork."""
    voting: int | None
    """Hard fork voting status."""
    window: int | None
    """Number of blocks over which current votes are cast. Default is `10080` blocks."""

    @override
    @staticmethod
    def deserialize(json: str) -> MoneroHardForkInfo:
        """
        Deserialize a MoneroHardForkInfo from a JSON string.

        :param str json: MoneroHardForkInfo in JSON format.
        :returns MoneroHardForkInfo: deserialized instance.
        :raises MoneroError: if `json` is not valid JSON. JSON of another shape is not checked.
        """
        ...

    def __init__(
        self, *,
        credits: int | None = None,
        top_block_hash: str | None = None,
        earliest_height: int | None = None,
        is_enabled: bool | None = None,
        state: int | None = None,
        threshold: int | None = None,
        version: int | None = None,
        num_votes: int | None = None,
        window: int | None = None,
        voting: int | None = None
    ) -> None:
        """
        Initialize a Monero hard fork info. The attributes that are not given keep the values of an empty one.

        :param int|None credits: if payment for RPC is enabled, the number of credits available to the requesting client. Otherwise, 0.
        :param str|None top_block_hash: if payment for RPC is enabled, the hash of the highest block in the chain. Otherwise, `None`.
        :param int|None earliest_height: block height at which hard fork would be enabled if voted in.
        :param bool|None is_enabled: tells if hard fork is enforced.
        :param int|None state: current hard fork state. `0` (There is likely a hard fork), `1` (An update is needed to fork properly), or `2` (Everything looks good).
        :param int|None threshold: minimum percent of votes to trigger hard fork. Default is 80.
        :param int|None version: the major block version for the fork.
        :param int|None num_votes: number of votes towards hard fork.
        :param int|None window: number of blocks over which current votes are cast. Default is `10080` blocks.
        :param int|None voting: hard fork voting status.
        """
        ...
