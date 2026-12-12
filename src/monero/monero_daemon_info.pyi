from typing_extensions import override

from .monero_network_type import MoneroNetworkType
from .monero_rpc_payment_info import MoneroRpcPaymentInfo


class MoneroDaemonInfo(MoneroRpcPaymentInfo):
    """Models information got from a Monero daemon."""

    adjusted_timestamp: int | None
    """Current time approximated from chain data, as Unix time."""
    block_size_limit: int | None
    """Backward compatibility, same as `block_weight_limit`, use that instead."""
    block_size_median: int | None
    """Backward compatibility, same as `block_weight_median`, use that instead."""
    block_weight_limit: int | None
    """Maximum allowed adjusted block size based on latest `100000` blocks."""
    block_weight_median: int | None
    """Median adjusted block size of latest `100000` blocks."""
    bootstrap_daemon_address: str | None
    """Bootstrap-node to give immediate usability to wallets while syncing by proxying RPC to it."""
    cumulative_difficulty_low: int | None
    """Least-significant 64 bits of the 128-bit cumulative difficulty."""
    cumulative_difficulty_high: int | None
    """Most-significant 64 bits of the 128-bit cumulative difficulty."""
    database_size: int | None
    """The size of the blockchain database, in bytes."""
    difficulty_low: int | None
    """The least-significant 64 bits of the 128-bit network difficulty."""
    difficulty_high: int | None
    """The most-significant 64 bits of the 128-bit network difficulty."""
    free_space: int | None
    """Available disk space on the node."""
    height: int | None
    """Current length of longest chain known to daemon."""
    height_without_bootstrap: int | None
    """Current length of the local chain of the daemon."""
    is_busy_syncing: bool | None
    """States if new blocks are being added (`True`) or not (`False`)."""
    is_offline: bool | None
    """States if the node is offline (`True`) or online (`False`)."""
    is_regtest: bool | None
    """States if the node is running in regtest mode (`True`) or not (`False`)."""
    is_restricted: bool | None
    """Indicates that the node RPC interface is restricted (`True`) or not (`False`)."""
    is_synchronized: bool | None
    """States if the node is synchronized (`True`) or not (`False`)."""
    network_type: MoneroNetworkType | None
    """Network type (`MAINNET`, `TESTNET`, or `STAGENET`)."""
    num_alt_blocks: int | None
    """Number of alternative blocks to main chain."""
    num_incoming_connections: int | None
    """Number of peers connected to and pulling from your node."""
    num_offline_peers: int | None
    """Number of peers that are marked as not reachable on the network."""
    num_online_peers: int | None
    """Number of peers that are marked as reachable on the network."""
    num_outgoing_connections: int | None
    """Number of peers that you are connected to and getting information from."""
    num_rpc_connections: int | None
    """Number of RPC client connected to the daemon (Including this RPC request)."""
    num_txs: int | None
    """Total number of non-coinbase transactions in the chain."""
    num_txs_pool: int | None
    """Number of transactions that have been broadcast but not included in a block."""
    start_timestamp: int | None
    """Start time of the daemon, as UNIX time."""
    target: int | None
    """Current target for next proof of work."""
    target_height: int | None
    """The height of the next block in the chain."""
    update_available: bool | None
    """States if a newer Monero software version is available."""
    version: str | None
    """The version of the Monero software the node is running."""
    was_bootstrap_ever_used: bool | None
    """States if a bootstrap node has ever been used since the daemon started."""

    @override
    @staticmethod
    def deserialize(json: str) -> MoneroDaemonInfo:
        """
        Deserialize a MoneroDaemonInfo from a JSON string.

        :param str json: MoneroDaemonInfo in JSON format.
        :returns MoneroDaemonInfo: deserialized instance.
        :raises MoneroError: if `json` is not valid JSON. JSON of another shape is not checked.
        """
        ...

    def __init__(
        self, *,
        credits: int | None = None,
        top_block_hash: str | None = None,
        version: str | None = None,
        num_alt_blocks: int | None = None,
        block_size_limit: int | None = None,
        block_size_median: int | None = None,
        block_weight_limit: int | None = None,
        block_weight_median: int | None = None,
        bootstrap_daemon_address: str | None = None,
        difficulty_low: int | None = None,
        difficulty_high: int | None = None,
        cumulative_difficulty_low: int | None = None,
        cumulative_difficulty_high: int | None = None,
        free_space: int | None = None,
        num_offline_peers: int | None = None,
        num_online_peers: int | None = None,
        height: int | None = None,
        height_without_bootstrap: int | None = None,
        network_type: MoneroNetworkType | None = None,
        is_offline: bool | None = None,
        num_incoming_connections: int | None = None,
        num_outgoing_connections: int | None = None,
        num_rpc_connections: int | None = None,
        start_timestamp: int | None = None,
        adjusted_timestamp: int | None = None,
        target: int | None = None,
        target_height: int | None = None,
        num_txs: int | None = None,
        num_txs_pool: int | None = None,
        was_bootstrap_ever_used: bool | None = None,
        database_size: int | None = None,
        update_available: bool | None = None,
        is_busy_syncing: bool | None = None,
        is_synchronized: bool | None = None,
        is_restricted: bool | None = None,
        is_regtest: bool | None = None
    ) -> None:
        """
        Initialize a Monero daemon info. The attributes that are not given keep the values of an empty one.

        :param int|None credits: if payment for RPC is enabled, the number of credits available to the requesting client. Otherwise, 0.
        :param str|None top_block_hash: if payment for RPC is enabled, the hash of the highest block in the chain. Otherwise, `None`.
        :param str|None version: the version of the Monero software the node is running.
        :param int|None num_alt_blocks: number of alternative blocks to main chain.
        :param int|None block_size_limit: backward compatibility, same as `block_weight_limit`, use that instead.
        :param int|None block_size_median: backward compatibility, same as `block_weight_median`, use that instead.
        :param int|None block_weight_limit: maximum allowed adjusted block size based on latest `100000` blocks.
        :param int|None block_weight_median: median adjusted block size of latest `100000` blocks.
        :param str|None bootstrap_daemon_address: bootstrap-node to give immediate usability to wallets while syncing by proxying RPC to it.
        :param int|None difficulty_low: the least-significant 64 bits of the 128-bit network difficulty.
        :param int|None difficulty_high: the most-significant 64 bits of the 128-bit network difficulty.
        :param int|None cumulative_difficulty_low: least-significant 64 bits of the 128-bit cumulative difficulty.
        :param int|None cumulative_difficulty_high: most-significant 64 bits of the 128-bit cumulative difficulty.
        :param int|None free_space: available disk space on the node.
        :param int|None num_offline_peers: number of peers that are marked as not reachable on the network.
        :param int|None num_online_peers: number of peers that are marked as reachable on the network.
        :param int|None height: current length of longest chain known to daemon.
        :param int|None height_without_bootstrap: current length of the local chain of the daemon.
        :param MoneroNetworkType|None network_type: network type (`MAINNET`, `TESTNET`, or `STAGENET`).
        :param bool|None is_offline: states if the node is offline (`True`) or online (`False`).
        :param int|None num_incoming_connections: number of peers connected to and pulling from your node.
        :param int|None num_outgoing_connections: number of peers that you are connected to and getting information from.
        :param int|None num_rpc_connections: number of RPC client connected to the daemon (Including this RPC request).
        :param int|None start_timestamp: start time of the daemon, as UNIX time.
        :param int|None adjusted_timestamp: current time approximated from chain data, as Unix time.
        :param int|None target: current target for next proof of work.
        :param int|None target_height: the height of the next block in the chain.
        :param int|None num_txs: total number of non-coinbase transactions in the chain.
        :param int|None num_txs_pool: number of transactions that have been broadcast but not included in a block.
        :param bool|None was_bootstrap_ever_used: states if a bootstrap node has ever been used since the daemon started.
        :param int|None database_size: the size of the blockchain database, in bytes.
        :param bool|None update_available: states if a newer Monero software version is available.
        :param bool|None is_busy_syncing: states if new blocks are being added (`True`) or not (`False`).
        :param bool|None is_synchronized: states if the node is synchronized (`True`) or not (`False`).
        :param bool|None is_restricted: indicates that the node RPC interface is restricted (`True`) or not (`False`).
        :param bool|None is_regtest: states if the node is running in regtest mode (`True`) or not (`False`).
        """
        ...
