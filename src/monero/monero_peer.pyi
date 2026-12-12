from .serializable_struct import SerializableStruct
from .monero_connection_type import MoneroConnectionType


class MoneroPeer(SerializableStruct):
    """Models a peer to the daemon."""

    address: str | None
    """The peer's address, actually IPv4 & port."""
    avg_download: int | None
    """Average bytes of data downloaded by node."""
    avg_upload: int | None
    """Average bytes of data uploaded by node."""
    connection_type: MoneroConnectionType | None
    """Type of peer connection."""
    current_download: int | None
    """Current bytes downloaded by node."""
    current_upload: int | None
    """Current bytes uploaded by node."""
    hash: str | None
    """Peer hash."""
    height: int | None
    """The peer blockchain height."""
    host: str | None
    """The peer host."""
    id: str | None
    """The node's ID on the network."""
    is_incoming: bool | None
    """Indicates if peer is pulling blocks from node."""
    is_local_host: bool | None
    """Indicates if peer is localhost."""
    is_local_ip: bool | None
    """Indicates if peer has a local ip address."""
    is_online: bool | None
    """Indicates if the peer is online."""
    last_seen_timestamp: int | None
    """Last activity timestamp of this peer."""
    live_time: int | None
    """Length of time the peer has been online."""
    num_receives: int | None
    """Total number of messages received from this peer."""
    num_sends: int | None
    """Total number of messages sent to this peer."""
    num_support_flags: int | None
    """Support flags number."""
    port: int | None
    """The port that the node is using to connect to the network."""
    pruning_seed: int | None
    """Block height at which pruning began."""
    receive_idle_time: int | None
    """Seconds since last data was received from this peer."""
    rpc_credits_per_hash: int | None
    """Credits for every hash calculated by client."""
    rpc_port: int | None
    """Peer RPC port."""
    send_idle_time: int | None
    """Seconds since the last data sent to this peer."""
    state: str | None
    """Peer state."""

    @staticmethod
    def deserialize(json: str) -> MoneroPeer:
        """
        Deserialize a MoneroPeer from a JSON string.

        :param str json: MoneroPeer in JSON format.
        :returns MoneroPeer: deserialized instance.
        :raises MoneroError: if `json` is not valid JSON. JSON of another shape is not checked.
        """
        ...

    def __init__(
        self, *,
        id: str | None = None,
        address: str | None = None,
        host: str | None = None,
        port: int | None = None,
        is_online: bool | None = None,
        last_seen_timestamp: int | None = None,
        pruning_seed: int | None = None,
        rpc_port: int | None = None,
        rpc_credits_per_hash: int | None = None,
        hash: str | None = None,
        avg_download: int | None = None,
        avg_upload: int | None = None,
        current_download: int | None = None,
        current_upload: int | None = None,
        height: int | None = None,
        is_incoming: bool | None = None,
        live_time: int | None = None,
        is_local_ip: bool | None = None,
        is_local_host: bool | None = None,
        num_receives: int | None = None,
        num_sends: int | None = None,
        receive_idle_time: int | None = None,
        send_idle_time: int | None = None,
        state: str | None = None,
        num_support_flags: int | None = None,
        connection_type: MoneroConnectionType | None = None
    ) -> None:
        """
        Initialize a Monero peer. The attributes that are not given keep the values of an empty one.

        :param str|None id: the node's ID on the network.
        :param str|None address: the peer's address, actually IPv4 & port.
        :param str|None host: the peer host.
        :param int|None port: the port that the node is using to connect to the network.
        :param bool|None is_online: indicates if the peer is online.
        :param int|None last_seen_timestamp: last activity timestamp of this peer.
        :param int|None pruning_seed: block height at which pruning began.
        :param int|None rpc_port: peer RPC port.
        :param int|None rpc_credits_per_hash: credits for every hash calculated by client.
        :param str|None hash: peer hash.
        :param int|None avg_download: average bytes of data downloaded by node.
        :param int|None avg_upload: average bytes of data uploaded by node.
        :param int|None current_download: current bytes downloaded by node.
        :param int|None current_upload: current bytes uploaded by node.
        :param int|None height: the peer blockchain height.
        :param bool|None is_incoming: indicates if peer is pulling blocks from node.
        :param int|None live_time: length of time the peer has been online.
        :param bool|None is_local_ip: indicates if peer has a local ip address.
        :param bool|None is_local_host: indicates if peer is localhost.
        :param int|None num_receives: total number of messages received from this peer.
        :param int|None num_sends: total number of messages sent to this peer.
        :param int|None receive_idle_time: seconds since last data was received from this peer.
        :param int|None send_idle_time: seconds since the last data sent to this peer.
        :param str|None state: peer state.
        :param int|None num_support_flags: support flags number.
        :param MoneroConnectionType|None connection_type: type of peer connection.
        """
        ...
