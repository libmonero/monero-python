import typing

from .monero_daemon_listener import MoneroDaemonListener
from .monero_daemon_update_check_result import MoneroDaemonUpdateCheckResult
from .monero_daemon_update_download_result import MoneroDaemonUpdateDownloadResult
from .monero_generate_blocks_result import MoneroGenerateBlocksResult
from .monero_alt_chain import MoneroAltChain
from .monero_block import MoneroBlock
from .monero_block_header import MoneroBlockHeader
from .monero_block_template import MoneroBlockTemplate
from .monero_fee_estimate import MoneroFeeEstimate
from .monero_hard_fork_info import MoneroHardForkInfo
from .monero_daemon_info import MoneroDaemonInfo
from .monero_key_image_spent_status import MoneroKeyImageSpentStatus
from .monero_peer import MoneroPeer
from .monero_miner_tx_sum import MoneroMinerTxSum
from .monero_mining_status import MoneroMiningStatus
from .monero_output_distribution_entry import MoneroOutputDistributionEntry
from .monero_output_histogram_entry import MoneroOutputHistogramEntry
from .monero_output import MoneroOutput
from .monero_tx import MoneroTx
from .monero_ban import MoneroBan
from .monero_daemon_sync_info import MoneroDaemonSyncInfo
from .monero_tx_backlog_entry import MoneroTxBacklogEntry
from .monero_tx_pool_stats import MoneroTxPoolStats
from .monero_version import MoneroVersion
from .monero_prune_result import MoneroPruneResult
from .monero_submit_tx_result import MoneroSubmitTxResult
from .monero_miner_data import MoneroMinerData
from .monero_auxiliary_pow import MoneroAuxiliaryPow
from .monero_add_auxiliary_pow_result import MoneroAddAuxiliaryPowResult
from .monero_daemon_network_stats import MoneroDaemonNetworkStats
from .monero_get_blocks_by_hash_result import MoneroGetBlocksByHashResult
from .monero_get_block_hashes_result import MoneroGetBlockHashesResult


class MoneroDaemon:
    """Monero daemon interface."""

    def __init__(self) -> None:
        """Initialize a Monero daemon."""
        ...

    def add_listener(self, listener: MoneroDaemonListener) -> None:
        """
        Register a listener to receive daemon notifications.

        The daemon keeps the listener alive until it is removed, and adding it again does nothing.

        :param MoneroDaemonListener listener: the listener to register.
        """
        ...

    def add_auxiliary_pow(self, block_template_blob: str, aux_pow: list[MoneroAuxiliaryPow]) -> MoneroAddAuxiliaryPowResult:
        """
        Add auxiliary proof-of-work to a block template for merge mining.

        :param str block_template_blob: the block template blob to add auxiliary PoW to.
        :param list[MoneroAuxiliaryPow] aux_pow: identifies each auxiliary chain by id and its block's PoW hash.
        :returns MoneroAddAuxiliaryPowResult: the updated block template along with the (possibly reordered) auxiliary PoW.
        :raises MoneroError: with MoneroDaemonRpc, if the daemon does not answer.
        :raises MoneroRpcError: with MoneroDaemonRpc, if the daemon answers with an error.
        """
        ...

    def calculate_pow(self, major_version: int, height: int, block_blob: str, seed_hash: str) -> str:
        """
        Calculate the proof-of-work hash of a mined block.

        :param int major_version: the block's major version.
        :param int height: the block's height.
        :param str block_blob: the block's blob to hash.
        :param str seed_hash: the seed hash used to select the RandomX dataset/cache.
        :returns str: the block's proof-of-work hash.
        :raises MoneroError: with MoneroDaemonRpc, if the daemon does not answer.
        :raises MoneroRpcError: with MoneroDaemonRpc, if the daemon answers with an error.
        """
        ...

    def check_for_update(self) -> MoneroDaemonUpdateCheckResult:
        """
        Check for update.

        :returns MoneroDaemonUpdateCheckResult: the result of the update check.
        :raises MoneroError: with MoneroDaemonRpc, if the daemon does not answer.
        :raises MoneroRpcError: with MoneroDaemonRpc, if the daemon answers with an error.
        """
        ...

    def download_update(self, path: str = '') -> MoneroDaemonUpdateDownloadResult:
        """
        Download an update.

        :param str path: download path.
        :returns MoneroDaemonUpdateDownloadResult: the result of the update download.
        :raises MoneroError: with MoneroDaemonRpc, if the daemon does not answer.
        :raises MoneroRpcError: with MoneroDaemonRpc, if the daemon answers with an error.
        """
        ...

    def flush_cache(self, bad_blocks: bool = False) -> None:
        """
        Flush the daemon's invalid block and transaction caches.

        :param bool bad_blocks: specifies to also flush the bad blocks cache.
        :raises MoneroError: with MoneroDaemonRpc, if the daemon does not answer.
        :raises MoneroRpcError: with MoneroDaemonRpc, if the daemon answers with an error.
        """
        ...

    @typing.overload
    def flush_tx_pool(self) -> None:
        """
        Flush transactions from the tx pool.

        :raises MoneroError: with MoneroDaemonRpc, if the daemon does not answer.
        :raises MoneroRpcError: with MoneroDaemonRpc, if the daemon answers with an error.
        """
        ...

    @typing.overload
    def flush_tx_pool(self, hash: str) -> None:
        """
        Flush transaction from the tx pool.

        :param str hash: hash of the transaction to flush from tx pool.
        :raises MoneroError: with MoneroDaemonRpc, if the daemon does not answer.
        :raises MoneroRpcError: with MoneroDaemonRpc, if the daemon answers with an error.
        """
        ...

    @typing.overload
    def flush_tx_pool(self, hashes: list[str]) -> None:
        """
        Flush transactions from the tx pool.

        :param list[str] hashes: are hashes of transactions to flush.
        :raises MoneroError: with MoneroDaemonRpc, if the daemon does not answer.
        :raises MoneroRpcError: with MoneroDaemonRpc, if the daemon answers with an error.
        """
        ...

    def get_alt_block_hashes(self) -> list[str]:
        """
        Get known block hashes which are not on the main chain.

        :returns list[str]: known block hashes which are not on the main chain.
        :raises MoneroError: with MoneroDaemonRpc, if the daemon does not answer.
        :raises MoneroRpcError: with MoneroDaemonRpc, if the daemon answers with an error.
        """
        ...

    def get_alt_chains(self) -> list[MoneroAltChain]:
        """
        Get alternative chains seen by the node.

        :returns list[MoneroAltChain]: alternative chains seen by the node.
        :raises MoneroError: with MoneroDaemonRpc, if the daemon does not answer.
        :raises MoneroRpcError: with MoneroDaemonRpc, if the daemon answers with an error.
        """
        ...

    def get_block_by_hash(self, hash: str) -> MoneroBlock:
        """
        Get a block by hash.

        :param str hash: is the hash of the block to get.
        :returns MoneroBlock: the block with the given hash.
        :raises MoneroError: with MoneroDaemonRpc, if the daemon does not answer.
        :raises MoneroRpcError: with MoneroDaemonRpc, if the daemon answers with an error.
        """
        ...

    def get_block_by_height(self, height: int) -> MoneroBlock:
        """
        Get a block by height.

        :param int height: is the height of the block to get.
        :returns MoneroBlock: the block at the given height.
        :raises MoneroError: with MoneroDaemonRpc, if the daemon does not answer.
        :raises MoneroRpcError: with MoneroDaemonRpc, if the daemon answers with an error.
        """
        ...

    def get_block_hash(self, height: int) -> str:
        """
        Get a block's hash by its height.

        :param int height: is the height of the block hash to get.
        :returns str: the block's hash at the given height.
        :raises MoneroError: with MoneroDaemonRpc, if the daemon does not answer.
        :raises MoneroRpcError: with MoneroDaemonRpc, if the daemon answers with an error.
        """
        ...

    def get_block_hashes(self, block_hashes: list[str]) -> MoneroGetBlockHashesResult:
        """
        Get block hashes as a binary request to the daemon.

        :param list[str] block_hashes: a short chain history; first 10 block hashes go
         sequential, next go in pow(2,n) offset, like 2, 4, 8, 16, 32, 64 and so on, and
         the last one is always the genesis block, which is required or the request fails.
        :returns MoneroGetBlockHashesResult: the requested hashes plus their start height
         and the daemon's current chain height; the hash range starts at and includes the
         last one the daemon has in common with `block_hashes` (not the one after it); if
         `block_hashes[0]` already matches the daemon's tip, exactly one hash (the tip itself)
         comes back.

        :raises MoneroError: with MoneroDaemonRpc, if the daemon does not answer.
        :raises MoneroRpcError: with MoneroDaemonRpc, if the daemon answers with an error.
        """
        ...

    def get_block_header_by_hash(self, hash: str) -> MoneroBlockHeader:
        """
        Get a block header by its hash.

        :param str hash: is the hash of the block to get the header of.
        :returns MoneroBlockHeader: the block's header.
        :raises MoneroError: with MoneroDaemonRpc, if the daemon does not answer.
        :raises MoneroRpcError: with MoneroDaemonRpc, if the daemon answers with an error.
        """
        ...

    def get_block_header_by_height(self, height: int) -> MoneroBlockHeader:
        """
        Get a block header by its height.

        :param int height: is the height of the block to get the header of.
        :returns MoneroBlockHeader: the block's header.
        :raises MoneroError: with MoneroDaemonRpc, if the daemon does not answer.
        :raises MoneroRpcError: with MoneroDaemonRpc, if the daemon answers with an error.
        """
        ...

    def get_block_headers_by_range(self, start_height: int, end_height: int) -> list[MoneroBlockHeader]:
        """
        Get block headers for the given range.

        :param int|None start_height: is the start height lower bound inclusive (optional).
        :param int|None end_height: is the end height upper bound inclusive (optional).
        :returns list[MoneroBlockHeader]: block headers in the given range.
        :raises MoneroError: with MoneroDaemonRpc, if the daemon does not answer.
        :raises MoneroRpcError: with MoneroDaemonRpc, if the daemon answers with an error.
        """
        ...

    def get_block_template(self, wallet_address: str, reserve_size: int | None = None) -> MoneroBlockTemplate:
        """
        Get a block template for mining a new block.

        :param str wallet_address: is the address of the wallet to receive miner transactions if block is successfully mined.
        :param int|None reserve_size: is the reserve size (optional).
        :returns MoneroBlockTemplate: a block template for mining a new block.
        :raises MoneroError: with MoneroDaemonRpc, if the daemon does not answer.
        :raises MoneroRpcError: with MoneroDaemonRpc, if the daemon answers with an error.
        """
        ...

    def get_blocks_by_hash(self, block_hashes: list[str], start_height: int, prune: bool, max_block_count: int = 0) -> MoneroGetBlocksByHashResult:
        """
        Get blocks by hash.

        :param list[str] block_hashes: a short chain history; first 10 block hashes go
         sequential, next go in pow(2,n) offset, and the last one is always the genesis block.
        :param int start_height: the start height to resume from; when non-zero the daemon
         skips the search for the last common block and uses it as-is, ignoring `block_hashes`,
         except when `block_hashes[0]` already matches the daemon's tip, which short-circuits
         to an empty result (see the return value) before `start_height` is consulted.
        :param bool prune: whether returned blocks should be pruned.
        :param int max_block_count: caps how many blocks the daemon returns in one call
         (0 leaves it to the daemon's own default limit); use it to chunk large ranges instead
         of taking whatever the daemon hands back.
        :returns MoneroGetBlocksByHashResult: the retrieved blocks plus the daemon's current
         chain height; the blocks are not a lookup of `block_hashes`, so their heights will not
         line up with `block_hashes` one to one; the range starts at and includes the resume
         point (the common block found, or `start_height` itself when non-zero), not the block
         after it; if `block_hashes[0]` already matches the daemon's tip, an empty block list
         comes back (this check runs before `start_height` is consulted).

        :raises MoneroError: with MoneroDaemonRpc, if the daemon does not answer.
        :raises MoneroRpcError: with MoneroDaemonRpc, if the daemon answers with an error.
        """
        ...

    def get_blocks_by_height(self, heights: list[int]) -> list[MoneroBlock]:
        """
        Get blocks at the given heights.

        :param list[int] heights: are the heights of the blocks to get.
        :returns list[MoneroBlock]: blocks at the given heights.
        :raises MoneroError: with MoneroDaemonRpc, if the daemon does not answer.
        :raises MoneroRpcError: with MoneroDaemonRpc, if the daemon answers with an error.
        """
        ...

    def get_blocks_by_range(self, start_height: int | None, end_height: int | None) -> list[MoneroBlock]:
        """
        Get blocks in the given height range.

        :param int|None start_height: is the start height lower bound inclusive (optional).
        :param int|None end_height: is the end height upper bound inclusive (optional).
        :returns list[MoneroBlock]: blocks in the given height range.
        :raises MoneroError: with MoneroDaemonRpc, if the daemon does not answer.
        :raises MoneroRpcError: with MoneroDaemonRpc, if the daemon answers with an error.
        """
        ...

    def get_blocks_by_range_chunked(
        self,
        start_height: int | None,
        end_height: int | None,
        max_chunk_size: int | None = None,
    ) -> list[MoneroBlock]:
        """
        Get blocks in the given height range as chunked requests so that each request is
        not too big.

        :param int|None start_height: is the start height lower bound inclusive (optional).
        :param int|None end_height: is the end height upper bound inclusive (optional).
        :param int|None max_chunk_size: is the maximum chunk size in any one request (default 3,000,000 bytes).
        :returns list[MoneroBlock]: blocks in the given height range.
        :raises MoneroError: with MoneroDaemonRpc, if the daemon does not answer.
        :raises MoneroRpcError: with MoneroDaemonRpc, if the daemon answers with an error.
        """
        ...

    def get_download_limit(self) -> int:
        """
        Get the download bandwidth limit.

        :returns int: is the download bandwidth limit.
        :raises MoneroError: with MoneroDaemonRpc, if the daemon does not answer.
        :raises MoneroRpcError: with MoneroDaemonRpc, if the daemon answers with an error.
        """
        ...

    def get_fee_estimate(self, grace_blocks: int = 0) -> MoneroFeeEstimate:
        """
        Get mining fee estimates per kB.

        :param int grace_blocks: number of blocks we want the fee estimate to be valid for.
        :returns MoneroFeeEstimate: mining fee estimates per kB.
        :raises MoneroError: with MoneroDaemonRpc, if the daemon does not answer.
        :raises MoneroRpcError: with MoneroDaemonRpc, if the daemon answers with an error.
        """
        ...

    def get_hard_fork_info(self) -> MoneroHardForkInfo:
        """
        Look up information regarding hard fork voting and readiness.

        :returns MoneroHardForkInfo: hard fork information.
        :raises MoneroError: with MoneroDaemonRpc, if the daemon does not answer.
        :raises MoneroRpcError: with MoneroDaemonRpc, if the daemon answers with an error.
        """
        ...

    def get_height(self) -> int:
        """
        Get the number of blocks in the longest chain known to the node.

        :returns int: the number of blocks.
        :raises MoneroError: with MoneroDaemonRpc, if the daemon does not answer.
        :raises MoneroRpcError: with MoneroDaemonRpc, if the daemon answers with an error.
        """
        ...

    def get_info(self) -> MoneroDaemonInfo:
        """
        Get general information about the state of the node and the network.

        :returns MoneroDaemonInfo: general information about the node and network.
        :raises MoneroError: with MoneroDaemonRpc, if the daemon does not answer.
        :raises MoneroRpcError: with MoneroDaemonRpc, if the daemon answers with an error.
        """
        ...

    def get_key_image_spent_status(self, key_image: str) -> MoneroKeyImageSpentStatus:
        """
        Get the spent status of the given key image.

        :param str key_image: is key image hex to get the status of.
        :returns MoneroKeyImageSpentStatus: the status of the key image.
        :raises MoneroError: with MoneroDaemonRpc, if the daemon does not answer.
        :raises MoneroRpcError: with MoneroDaemonRpc, if the daemon answers with an error.
        """
        ...

    def get_key_image_spent_statuses(self, key_images: list[str]) -> list[MoneroKeyImageSpentStatus]:
        """
        Get the spent status of each given key image.

        :param list[str] key_images: are hex key images to get the statuses of.
        :returns list[MoneroKeyImageSpentStatus]: the spent status for each key image.
        :raises MoneroError: with MoneroDaemonRpc, if the daemon does not answer.
        :raises MoneroRpcError: with MoneroDaemonRpc, if the daemon answers with an error.
        """
        ...

    def get_known_peers(self) -> list[MoneroPeer]:
        """
        Get all known peers including their last known online status.

        :returns list[MoneroPeer]: the daemon's known peers.
        :raises MoneroError: with MoneroDaemonRpc, if the daemon does not answer.
        :raises MoneroRpcError: with MoneroDaemonRpc, if the daemon answers with an error.
        """
        ...

    def get_last_block_header(self) -> MoneroBlockHeader:
        """
        Get the last block's header.

        :returns MoneroBlockHeader: the last block's header.
        :raises MoneroError: with MoneroDaemonRpc, if the daemon does not answer.
        :raises MoneroRpcError: with MoneroDaemonRpc, if the daemon answers with an error.
        """
        ...

    def get_listeners(self) -> set[MoneroDaemonListener]:
        """
        Get the listeners registered with the daemon.

        :returns set[MoneroDaemonListener]: the registered listeners.
        """
        ...

    def get_miner_data(self) -> MoneroMinerData:
        """
        Get the data needed to construct a block template for mining, e.g. for use by a
        pool that assembles its own block templates.

        :returns MoneroMinerData: the current data for mining a new block.
        :raises MoneroError: with MoneroDaemonRpc, if the daemon does not answer.
        :raises MoneroRpcError: with MoneroDaemonRpc, if the daemon answers with an error.
        """
        ...

    def get_miner_tx_sum(self, height: int, num_blocks: int) -> MoneroMinerTxSum:
        """
        Gets the total emissions and fees from the genesis block to the current height.

        :param int height: is the height to start computing the miner sum.
        :param int num_blocks: are the number of blocks to include in the sum.
        :returns MoneroMinerTxSum: the sum emission and fees since the genesis block.
        :raises MoneroError: with MoneroDaemonRpc, if the daemon does not answer.
        :raises MoneroRpcError: with MoneroDaemonRpc, if the daemon answers with an error.
        """
        ...

    def get_mining_status(self) -> MoneroMiningStatus:
        """
        Get the daemon's mining status.

        :returns MoneroMiningStatus: the daemon's mining status.
        :raises MoneroError: with MoneroDaemonRpc, if the daemon does not answer.
        :raises MoneroRpcError: with MoneroDaemonRpc, if the daemon answers with an error.
        """
        ...

    def generate_blocks(
        self,
        wallet_address: str,
        num_blocks: int,
        prev_block_hash: str | None = None,
        starting_nonce: int | None = None,
    ) -> MoneroGenerateBlocksResult:
        """
        Generate blocks to a wallet address (regtest only).

        :param str wallet_address: is the address of the wallet to receive miner transactions if block is successfully mined.
        :param int num_blocks: is the number of blocks to generate.
        :param str|None prev_block_hash: is the hash of the previous block to build on top of (optional, builds on the current tip if not given).
        :param int|None starting_nonce: is the starting nonce to use (optional).
        :returns MoneroGenerateBlocksResult: the result of generating blocks; height is the height of the last block generated.
        :raises MoneroError: with MoneroDaemonRpc, if the daemon does not answer.
        :raises MoneroRpcError: with MoneroDaemonRpc, if the daemon answers with an error.
        """

    def get_output_distribution(
        self,
        amounts: list[int],
        is_cumulative: bool | None = None,
        start_height: int | None = None,
        end_height: int | None = None,
    ) -> list[MoneroOutputDistributionEntry]:
        """
        Creates an output distribution.

        :param list[int] amounts: are amounts of outputs to make the distribution with.
        :param bool|None is_cumulative: specifies if the results should be cumulative (optional).
        :param int|None start_height: is the start height lower bound inclusive (optional).
        :param int|None end_height: is the end height upper bound inclusive (optional).
        :returns list[MoneroOutputDistributionEntry]: output distribution entries meeting the parameters.
        :raises MoneroError: with MoneroDaemonRpc, if the daemon does not answer.
        :raises MoneroRpcError: with MoneroDaemonRpc, if the daemon answers with an error.
        """
        ...

    def get_output_histogram(
        self,
        amounts: list[int],
        min_count: int | None,
        max_count: int | None,
        is_unlocked: bool | None,
        recent_cutoff: int | None,
    ) -> list[MoneroOutputHistogramEntry]:
        """
        Get a histogram of output amounts. For all amounts (possibly filtered by
        parameters), gives the number of outputs on the chain for that amount.
        RingCT outputs counts as 0 amount.

        :param list[int] amounts: are amounts of outputs to make the histogram with (atomic-units).
        :param int|None min_count: filter amounts with at least this number of outputs.
        :param int|None max_count: filter amounts with at most this number of outputs.
        :param bool|None is_unlocked: makes a histogram with outputs with the specified lock state.
        :param int|None recent_cutoff: exclude outputs from older than this timestamp.
        :returns list[MoneroOutputHistogramEntry]: output histogram entries meeting the parameters.
        :raises MoneroError: with MoneroDaemonRpc, if the daemon does not answer.
        :raises MoneroRpcError: with MoneroDaemonRpc, if the daemon answers with an error.
        """
        ...

    def get_network_stats(self) -> MoneroDaemonNetworkStats:
        """
        Get network (bandwidth) statistics since the daemon started.

        :returns MoneroDaemonNetworkStats: the daemon's network statistics.
        :raises MoneroError: with MoneroDaemonRpc, if the daemon does not answer.
        :raises MoneroRpcError: with MoneroDaemonRpc, if the daemon answers with an error.
        """
        ...

    def get_output_indices(self, tx_hash: str) -> list[int]:
        """
        Get the global output index of each output in a transaction.

        :param str tx_hash: the hash of the transaction to get output indices for.
        :returns list[int]: the global output index of each output in the transaction, in order.
        :raises MoneroError: with MoneroDaemonRpc, if the daemon does not answer.
        :raises MoneroRpcError: with MoneroDaemonRpc, if the daemon answers with an error.
        """
        ...

    def get_outputs(self, outputs: list[MoneroOutput]) -> list[MoneroOutput]:
        """
        Get outputs identified by a list of output amounts and indices as a binary
        request.

        :param list[MoneroOutput] outputs: identify each output by amount and index.
        :returns list[MoneroOutput]: the identified outputs.
        :raises MoneroError: with MoneroDaemonRpc, if the daemon does not answer.
        :raises MoneroRpcError: with MoneroDaemonRpc, if the daemon answers with an error.
        """
        ...

    def get_peer_ban(self, address: str) -> MoneroBan:
        """
        Get the ban status of a peer node.

        :param str address: the address of the peer node to check, e.g. "1.2.3.4" or "1.2.3.4:18080".
        :returns MoneroBan: the peer's ban status.
        :raises MoneroError: with MoneroDaemonRpc, if the daemon does not answer.
        :raises MoneroRpcError: with MoneroDaemonRpc, if the daemon answers with an error.
        """
        ...

    def get_peer_bans(self) -> list[MoneroBan]:
        """
        Get peer bans.

        :returns list[MoneroBan]: entries about banned peers.
        :raises MoneroError: with MoneroDaemonRpc, if the daemon does not answer.
        :raises MoneroRpcError: with MoneroDaemonRpc, if the daemon answers with an error.
        """
        ...

    def get_peers(self) -> list[MoneroPeer]:
        """
        Get peers with active incoming or outgoing connections to the node.

        :returns list[MoneroPeer]: the daemon's peers.
        :raises MoneroError: with MoneroDaemonRpc, if the daemon does not answer.
        :raises MoneroRpcError: with MoneroDaemonRpc, if the daemon answers with an error.
        """
        ...

    def get_public_peers(self, include_offline: bool = False) -> list[MoneroPeer]:
        """
        Get public nodes known to the daemon.

        :param bool include_offline: specifies if offline nodes should be included.
        :returns list[MoneroPeer]: the daemon's known public nodes.
        :raises MoneroError: with MoneroDaemonRpc, if the daemon does not answer.
        :raises MoneroRpcError: with MoneroDaemonRpc, if the daemon answers with an error.
        """
        ...

    def get_sync_info(self) -> MoneroDaemonSyncInfo:
        """
        Get synchronization information.

        :returns MoneroDaemonSyncInfo: contains sync information.
        :raises MoneroError: with MoneroDaemonRpc, if the daemon does not answer.
        :raises MoneroRpcError: with MoneroDaemonRpc, if the daemon answers with an error.
        """
        ...

    def get_tx(self, tx_hash: str, prune: bool = False) -> MoneroTx | None:
        """
        Get a transaction by hash.

        :param str tx_hash: is the hash of the transaction to get.
        :param bool prune: specifies if the returned tx should be pruned (defaults to `False`).
        :returns MoneroTx | None: the transaction with the given hash or `None` if not found.
        :raises MoneroError: with MoneroDaemonRpc, if the daemon does not answer.
        :raises MoneroRpcError: with MoneroDaemonRpc, if the daemon answers with an error.
        """
        ...

    def get_tx_hex(self, tx_hash: str, prune: bool = False) -> str | None:
        """
        Get a transaction hex by hash.

        :param str tx_hash: is the hash of the transaction to get hex from.
        :param bool prune: specifies if the returned tx hex should be pruned (defaults to `False`).
        :returns str | None: the tx hex with the given hash.
        :raises MoneroError: with MoneroDaemonRpc, if the daemon does not answer.
        :raises MoneroRpcError: with MoneroDaemonRpc, if the daemon answers with an error.
        """
        ...

    def get_tx_hexes(self, tx_hashes: list[str], prune: bool = False) -> list[str]:
        """
        Get transaction hexes by hashes.

        :param list[str] tx_hashes: are hashes of transactions to get hexes from
        :param bool prune: specifies if the returned tx hexes should be pruned (defaults to `False`).
        :returns list[str]: are the tx hexes.
        :raises MoneroError: with MoneroDaemonRpc, if the daemon does not answer.
        :raises MoneroRpcError: with MoneroDaemonRpc, if the daemon answers with an error.
        """
        ...

    def get_tx_pool(self) -> list[MoneroTx]:
        """
        Get valid transactions seen by the node but not yet mined into a block, as well
        as spent key image information for the tx pool.

        :returns list[MoneroTx]: transactions in the transaction pool.
        :raises MoneroError: with MoneroDaemonRpc, if the daemon does not answer.
        :raises MoneroRpcError: with MoneroDaemonRpc, if the daemon answers with an error.
        """
        ...

    def get_tx_pool_backlog(self) -> list[MoneroTxBacklogEntry]:
        """
        Get all transaction pool backlog.

        :returns list[MoneroTxBacklogEntry]: transaction pool backlog entries.
        :raises MoneroError: with MoneroDaemonRpc, if the daemon does not answer.
        :raises MoneroRpcError: with MoneroDaemonRpc, if the daemon answers with an error.
        """
        ...

    def get_tx_pool_hashes(self) -> list[str]:
        """
        Get hashes of transactions in the transaction pool.

        :returns list[str]: hashes of transactions in the transaction pool.
        :raises MoneroError: with MoneroDaemonRpc, if the daemon does not answer.
        :raises MoneroRpcError: with MoneroDaemonRpc, if the daemon answers with an error.
        """
        ...

    def get_tx_pool_stats(self) -> MoneroTxPoolStats:
        """
        Get transaction pool statistics.

        :returns MoneroTxPoolStats: statistics about the transaction pool.
        :raises MoneroError: with MoneroDaemonRpc, if the daemon does not answer.
        :raises MoneroRpcError: with MoneroDaemonRpc, if the daemon answers with an error.
        """
        ...

    def get_txs(self, tx_hashes: list[str], prune: bool = False) -> list[MoneroTx]:
        """
        Get transactions by hashes.

        :param list[str] tx_hashes: are hashes of transactions to get.
        :param bool prune: specifies if the returned txs should be pruned (defaults to `False`).
        :returns list[MoneroTx]: found transactions with the given hashes.
        :raises MoneroError: with MoneroDaemonRpc, if the daemon does not answer.
        :raises MoneroRpcError: with MoneroDaemonRpc, if the daemon answers with an error.
        """
        ...

    def get_upload_limit(self) -> int:
        """
        Get the upload bandwidth limit.

        :returns int: is the upload bandwidth limit.
        :raises MoneroError: with MoneroDaemonRpc, if the daemon does not answer.
        :raises MoneroRpcError: with MoneroDaemonRpc, if the daemon answers with an error.
        """
        ...

    def get_version(self) -> MoneroVersion:
        """
        Gets the version of the daemon.

        :returns MoneroVersion: the version of the daemon.
        :raises MoneroError: with MoneroDaemonRpc, if the daemon does not answer.
        :raises MoneroRpcError: with MoneroDaemonRpc, if the daemon answers with an error.
        """
        ...

    def is_trusted(self) -> bool:
        """
        Indicates if the daemon is trusted or untrusted.

        :returns bool: `True` if the daemon is trusted, `False` otherwise.
        :raises MoneroError: with MoneroDaemonRpc, if the daemon does not answer.
        :raises MoneroRpcError: with MoneroDaemonRpc, if the daemon answers with an error.
        """
        ...

    def pop_blocks(self, num_blocks: int) -> int:
        """
        Pop (remove) blocks from the top of the blockchain.

        :param int num_blocks: the number of blocks to pop.
        :returns int: the blockchain height after popping the blocks.
        :raises MoneroError: with MoneroDaemonRpc, if the daemon does not answer.
        :raises MoneroRpcError: with MoneroDaemonRpc, if the daemon answers with an error.
        """
        ...

    def prune_blockchain(self, check: bool) -> MoneroPruneResult:
        """
        Prune the blockchain.

        :param bool check: specifies to check the pruning (default `False`).
        :returns MoneroPruneResult: the prune result.
        :raises MoneroError: with MoneroDaemonRpc, if the daemon does not answer.
        :raises MoneroRpcError: with MoneroDaemonRpc, if the daemon answers with an error.
        """
        ...

    def relay_tx_by_hash(self, tx_hash: str) -> None:
        """
        Relays a transaction by hash.

        :param str tx_hash: identifies the transaction to relay.
        :raises MoneroError: with MoneroDaemonRpc, if the daemon does not answer.
        :raises MoneroRpcError: with MoneroDaemonRpc, if the daemon answers with an error.
        """
        ...

    def relay_txs_by_hash(self, tx_hashes: list[str]) -> None:
        """
        Relays transactions by hash.

        :param list[str] tx_hashes: identify the transactions to relay.
        :raises MoneroError: with MoneroDaemonRpc, if the daemon does not answer.
        :raises MoneroRpcError: with MoneroDaemonRpc, if the daemon answers with an error.
        """
        ...

    def remove_bootstrap_daemon(self) -> None:
        """
        Disable the bootstrap daemon so the daemon no longer falls back to it.

        :raises MoneroError: with MoneroDaemonRpc, if the daemon does not answer.
        :raises MoneroRpcError: with MoneroDaemonRpc, if the daemon answers with an error.
        """
        ...

    def remove_listener(self, listener: MoneroDaemonListener) -> None:
        """
        Unregister a listener to receive daemon notifications.

        It returns when no notification of the listener is running, and the daemon lets go of the listener: with no other reference it is freed.

        :param MoneroDaemonListener listener: a previously registered listener to be unregistered.
        """
        ...

    def remove_listeners(self) -> None:
        """
        Unregister all listeners registered with the daemon, and let go of them.

        It returns when no notification is running.
        """
        ...

    def reset_download_limit(self) -> int:
        """
        Reset the download bandwidth limit.

        :returns int: the download bandwidth limit after resetting.
        :raises MoneroError: with MoneroDaemonRpc, if the daemon does not answer.
        :raises MoneroRpcError: with MoneroDaemonRpc, if the daemon answers with an error.
        """
        ...

    def reset_upload_limit(self) -> int:
        """
        Reset the upload bandwidth limit.

        :returns int: the upload bandwidth limit after resetting.
        :raises MoneroError: with MoneroDaemonRpc, if the daemon does not answer.
        :raises MoneroRpcError: with MoneroDaemonRpc, if the daemon answers with an error.
        """
        ...

    def save_blockchain(self) -> None:
        """
        Save (flush) the blockchain to disk.

        :raises MoneroError: with MoneroDaemonRpc, if the daemon does not answer.
        :raises MoneroRpcError: with MoneroDaemonRpc, if the daemon answers with an error.
        """
        ...

    def set_bootstrap_daemon(self, address: str, username: str = '', password: str = '', proxy: str = '') -> None:
        """
        Set the bootstrap daemon used by the daemon to serve requests while it is not
        fully synced, e.g. a remote node.

        :param str address: the bootstrap daemon's address (host:port), "auto" to select a
         public node automatically, or an empty string to disable the bootstrap daemon.
        :param str username: the username to authenticate with the bootstrap daemon (optional).
        :param str password: the password to authenticate with the bootstrap daemon (optional).
        :param str proxy: the proxy used to reach the bootstrap daemon, e.g. a SOCKS proxy (optional).
        :raises MoneroError: with MoneroDaemonRpc, if the daemon does not answer.
        :raises MoneroRpcError: with MoneroDaemonRpc, if the daemon answers with an error.
        """
        ...

    def set_download_limit(self, limit: int) -> int:
        """
        Set the download bandwidth limit.

        :param int limit: is the download limit to set (`-1` to reset to default).
        :returns int: is the new download limit after setting.
        :raises MoneroError: with MoneroDaemonRpc, if the daemon does not answer.
        :raises MoneroRpcError: with MoneroDaemonRpc, if the daemon answers with an error.
        """
        ...

    def set_incoming_peer_limit(self, limit: int) -> None:
        """
        Limit number of incoming peers.

        :param int limit: is the maximum number of incoming peers.
        :raises MoneroError: with MoneroDaemonRpc, if the daemon does not answer.
        :raises MoneroRpcError: with MoneroDaemonRpc, if the daemon answers with an error.
        """
        ...

    def set_outgoing_peer_limit(self, limit: int) -> None:
        """
        Limit number of outgoing peers.

        :param int limit: is the maximum number of outgoing peers.
        :raises MoneroError: with MoneroDaemonRpc, if the daemon does not answer.
        :raises MoneroRpcError: with MoneroDaemonRpc, if the daemon answers with an error.
        """
        ...

    def set_peer_ban(self, ban: MoneroBan) -> None:
        """
        Ban a peer node.

        :param MoneroBan ban: contains information about a node to ban.
        :raises MoneroError: with MoneroDaemonRpc, if the daemon does not answer.
        :raises MoneroRpcError: with MoneroDaemonRpc, if the daemon answers with an error.
        """
        ...

    def set_peer_bans(self, bans: list[MoneroBan]) -> None:
        """
        Ban peers nodes.

        :param list[MoneroBan] bans: are bans to apply against peer nodes.
        :raises MoneroError: with MoneroDaemonRpc, if the daemon does not answer.
        :raises MoneroRpcError: with MoneroDaemonRpc, if the daemon answers with an error.
        """
        ...

    def set_log_categories(self, categories: str = '') -> str:
        """
        Set the daemon's log categories.

        :param str categories: the log categories to set, e.g. "*:WARNING,net.p2p:DEBUG"
         (an empty string resets categories to the default).
        :returns str: the daemon's resulting log categories.
        :raises MoneroError: with MoneroDaemonRpc, if the daemon does not answer.
        :raises MoneroRpcError: with MoneroDaemonRpc, if the daemon answers with an error.
        """
        ...

    def set_log_hash_rate(self, is_visible: bool) -> None:
        """
        Show or hide the mining hash rate in the daemon's console log.

        :param bool is_visible: specifies if the hash rate should be logged.
        :raises MoneroError: with MoneroDaemonRpc, if the daemon does not answer.
        :raises MoneroRpcError: with MoneroDaemonRpc, if the daemon answers with an error.
        """
        ...

    def set_log_level(self, level: int) -> None:
        """
        Set the daemon's log level.

        :param int level: the log level to set, from 0 (least verbose) to 4 (most verbose).
        :raises MoneroError: with MoneroDaemonRpc, if the daemon does not answer.
        :raises MoneroRpcError: with MoneroDaemonRpc, if the daemon answers with an error.
        """
        ...

    def set_upload_limit(self, limit: int) -> int:
        """
        Set the upload bandwidth limit.

        :param int limit: is the upload limit to set (`-1` to reset to default).
        :returns int: is the new upload limit after setting.
        :raises MoneroError: with MoneroDaemonRpc, if the daemon does not answer.
        :raises MoneroRpcError: with MoneroDaemonRpc, if the daemon answers with an error.
        """
        ...

    def start_mining(self, address: str, num_threads: int | None, is_background: bool | None, ignore_battery: bool | None) -> None:
        """
        Start mining.

        :param str address: is the address given miner rewards if the daemon mines a block.
        :param int|None num_threads: is the number of mining threads to run.
        :param bool|None is_background: specifies if the miner should run in the background or not.
        :param bool|None ignore_battery: specifies if the battery state (e.g. on laptop) should be ignored or not.
        :raises MoneroError: with MoneroDaemonRpc, if the daemon does not answer.
        :raises MoneroRpcError: with MoneroDaemonRpc, if the daemon answers with an error.
        """
        ...

    def stop(self) -> None:
        """
        Safely disconnect and shut down the daemon.

        :raises MoneroError: with MoneroDaemonRpc, if the daemon does not answer.
        :raises MoneroRpcError: with MoneroDaemonRpc, if the daemon answers with an error.
        """
        ...

    def stop_mining(self) -> None:
        """
        Stop mining.

        :raises MoneroError: with MoneroDaemonRpc, if the daemon does not answer.
        :raises MoneroRpcError: with MoneroDaemonRpc, if the daemon answers with an error.
        """
        ...

    def submit_block(self, block_blob: str) -> None:
        """
        Submit a mined block to the network.

        :param str block_blob: is the mined block to submit.
        :raises MoneroError: with MoneroDaemonRpc, if the daemon does not answer.
        :raises MoneroRpcError: with MoneroDaemonRpc, if the daemon answers with an error.
        """
        ...

    def submit_blocks(self, block_blobs: list[str]) -> None:
        """
        Submit mined blocks to the network.

        :param list[str] block_blobs: are the mined blocks to submit.
        :raises MoneroError: with MoneroDaemonRpc, if the daemon does not answer.
        :raises MoneroRpcError: with MoneroDaemonRpc, if the daemon answers with an error.
        """
        ...

    def submit_tx_hex(self, tx_hex: str, do_not_relay: bool = False) -> MoneroSubmitTxResult:
        """
        Submits a transaction to the daemon's pool.

        :param str tx_hex: is the raw transaction hex to submit.
        :param bool do_not_relay: checks the transaction and keeps it in the pool of the daemon, without relaying it to the network (default `False`).
        :returns MoneroSubmitTxResult: the submission results.
        :raises MoneroError: with MoneroDaemonRpc, if the daemon does not answer.
        :raises MoneroRpcError: with MoneroDaemonRpc, if the daemon answers with an error.
        """
        ...

    def wait_for_next_block_header(self) -> MoneroBlockHeader:
        """
        Get the header of the next block added to the chain.

        :returns MoneroBlockHeader: the header of the next block added to the chain.
        :raises MoneroError: with MoneroDaemonRpc, if the daemon does not answer.
        :raises MoneroRpcError: with MoneroDaemonRpc, if the daemon answers with an error.
        """
        ...
