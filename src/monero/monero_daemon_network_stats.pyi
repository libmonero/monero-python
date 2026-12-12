from typing_extensions import override

from .monero_rpc_payment_info import MoneroRpcPaymentInfo


class MoneroDaemonNetworkStats(MoneroRpcPaymentInfo):
    """Models daemon network (bandwidth) statistics since the daemon started."""

    start_time: int | None
    """Unix timestamp when the statistics window started."""
    total_packets_in: int | None
    """Total number of packets received."""
    total_bytes_in: int | None
    """Total number of bytes received."""
    total_packets_out: int | None
    """Total number of packets sent."""
    total_bytes_out: int | None
    """Total number of bytes sent."""

    @override
    @staticmethod
    def deserialize(json: str) -> MoneroDaemonNetworkStats:
        """
        Deserialize a MoneroDaemonNetworkStats from a JSON string.

        :param str json: MoneroDaemonNetworkStats in JSON format.
        :returns MoneroDaemonNetworkStats: deserialized instance.
        :raises MoneroError: if `json` is not valid JSON. JSON of another shape is not checked.
        """
        ...

    def __init__(
        self, *,
        credits: int | None = None,
        top_block_hash: str | None = None,
        start_time: int | None = None,
        total_packets_in: int | None = None,
        total_bytes_in: int | None = None,
        total_packets_out: int | None = None,
        total_bytes_out: int | None = None
    ) -> None:
        """
        Initialize a Monero daemon network stats. The attributes that are not given keep the values of an empty one.

        :param int|None credits: if payment for RPC is enabled, the number of credits available to the requesting client. Otherwise, 0.
        :param str|None top_block_hash: if payment for RPC is enabled, the hash of the highest block in the chain. Otherwise, `None`.
        :param int|None start_time: unix timestamp when the statistics window started.
        :param int|None total_packets_in: total number of packets received.
        :param int|None total_bytes_in: total number of bytes received.
        :param int|None total_packets_out: total number of packets sent.
        :param int|None total_bytes_out: total number of bytes sent.
        """
        ...
