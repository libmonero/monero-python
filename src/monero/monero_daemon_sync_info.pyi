from typing_extensions import override

from .monero_peer import MoneroPeer
from .monero_rpc_payment_info import MoneroRpcPaymentInfo
from .monero_connection_span import MoneroConnectionSpan


class MoneroDaemonSyncInfo(MoneroRpcPaymentInfo):
    """Models daemon synchronization information."""

    height: int | None
    """Daemon blockchain height."""
    next_needed_pruning_seed: int | None
    """The next pruning seed needed for pruned sync."""
    overview: str | None
    """
    Overview of current block queue where each character in the string represents a block set in the queue.
    `'.' = requested but not received, 'o' = set received, 'm' = received set that matches the next blocks needed`
    """
    peers: list[MoneroPeer]
    """List of peers connected to the node"""
    spans: list[MoneroConnectionSpan]
    """Currently connected peers to download blocks from."""
    target_height: int | None
    """Target height the node is syncing from (will be 0 if node is fully synced)."""

    @override
    @staticmethod
    def deserialize(json: str) -> MoneroDaemonSyncInfo:
        """
        Deserialize a MoneroDaemonSyncInfo from a JSON string.

        :param str json: MoneroDaemonSyncInfo in JSON format.
        :returns MoneroDaemonSyncInfo: deserialized instance.
        :raises MoneroError: if `json` is not valid JSON. JSON of another shape is not checked.
        """
        ...

    def __init__(
        self, *,
        credits: int | None = None,
        top_block_hash: str | None = None,
        height: int | None = None,
        peers: list[MoneroPeer] | None = None,
        spans: list[MoneroConnectionSpan] | None = None,
        target_height: int | None = None,
        next_needed_pruning_seed: int | None = None,
        overview: str | None = None
    ) -> None:
        """
        Initialize a Monero daemon sync info. The attributes that are not given keep the values of an empty one.

        :param int|None credits: if payment for RPC is enabled, the number of credits available to the requesting client. Otherwise, 0.
        :param str|None top_block_hash: if payment for RPC is enabled, the hash of the highest block in the chain. Otherwise, `None`.
        :param int|None height: daemon blockchain height.
        :param list[MoneroPeer]|None peers: list of peers connected to the node
        :param list[MoneroConnectionSpan]|None spans: currently connected peers to download blocks from.
        :param int|None target_height: target height the node is syncing from (will be 0 if node is fully synced).
        :param int|None next_needed_pruning_seed: the next pruning seed needed for pruned sync.
        :param str|None overview: overview of current block queue where each character in the string represents a block set in the queue. `'.' = requested but not received, 'o' = set received, 'm' = received set that matches the next blocks needed`
        """
        ...
