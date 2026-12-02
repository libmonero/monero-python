from __future__ import annotations

import json
import logging

from typing import Any

import pytest
from monero import (
    MoneroConnectionType, MoneroDaemonRpc, MoneroError, MoneroKeyImageSpentStatus, MoneroNetworkType
)

from utils import BaseTestClass, FakeRawRpcServer

logger: logging.Logger = logging.getLogger("TestMoneroDaemonRpcResponses")

HASH: str = "a" * 64
NO_HASH: str = "0" * 64


def _json_rpc(result: object) -> dict[str, Any]:
    """The JSON-RPC response of a daemon with a result."""
    return {"jsonrpc": "2.0", "id": "0", "result": result}


def _peer(address_type: int, port: str = "18080") -> dict[str, Any]:
    """A peer, as a daemon gives it."""
    return {
        "address": f"1.2.3.4:{port}", "address_type": address_type, "avg_download": 1, "avg_upload": 2, "connection_id": "c" * 32,
        "current_download": 3, "current_upload": 4, "height": 100, "host": "1.2.3.4", "incoming": False, "ip": "1.2.3.4", "live_time": 5,
        "local_ip": False, "localhost": False, "peer_id": "d" * 16, "port": port, "pruning_seed": 0, "recv_count": 6, "recv_idle_time": 7,
        "rpc_credits_per_hash": 0, "rpc_port": 0, "send_count": 8, "send_idle_time": 9, "state": "normal", "support_flags": 1
    }


def _pool_tx(**fields: Any) -> dict[str, Any]:
    """A tx of the pool, as a daemon gives it, with the fields of its failure as the test sets them."""
    tx_json: dict[str, Any] = {
        "version": 2, "unlock_time": 0,
        "vin": [{"key": {"amount": 0, "key_offsets": [1, 2], "k_image": "b" * 64}}],
        "vout": [{"amount": 0, "target": {"tagged_key": {"key": "c" * 64, "view_tag": "dd"}}}],
        "extra": [1, 2, 3], "rct_signatures": {"type": 6, "txnFee": 100}
    }
    tx_json.update(fields.pop("tx_json", {}))
    tx: dict[str, Any] = {
        "id_hash": HASH, "blob_size": 100, "weight": 100, "fee": 100, "max_used_block_height": 0, "max_used_block_id_hash": NO_HASH,
        "last_failed_height": 0, "last_failed_id_hash": NO_HASH, "receive_time": 1700000000, "relayed": True, "kept_by_block": False,
        "do_not_relay": False, "double_spend_seen": False, "tx_blob": "00", "tx_json": json.dumps(tx_json)
    }
    tx.update(fields)
    return tx


@pytest.mark.unit
class TestMoneroDaemonRpcResponses(BaseTestClass):
    """Daemon rpc client unit tests of what it makes of the responses that a daemon gives, with the ones that the daemon of the integration
    tests rarely does: failed txs, peers of every kind, connections that are syncing, and a network that is not the main one."""

    #region Tests

    # Can get the status of the key images
    def test_get_key_image_spent_statuses(self) -> None:
        with FakeRawRpcServer() as server:
            server.set_response("/is_key_image_spent", {"status": "OK", "spent_status": [0, 1, 2]})
            statuses = MoneroDaemonRpc(server.uri).get_key_image_spent_statuses([HASH, HASH, HASH])
        assert list(statuses) == [MoneroKeyImageSpentStatus.NOT_SPENT, MoneroKeyImageSpentStatus.CONFIRMED, MoneroKeyImageSpentStatus.TX_POOL]

    # Can raise an error for a status of a key image that the daemon does not have
    def test_get_key_image_spent_statuses_not_valid(self) -> None:
        with FakeRawRpcServer() as server:
            server.set_response("/is_key_image_spent", {"status": "OK", "spent_status": [3]})
            with pytest.raises(MoneroError) as exc_info:
                MoneroDaemonRpc(server.uri).get_key_image_spent_statuses([HASH])
        assert str(exc_info.value) == "Invalid key image spent status, expected 0-2:3"

    # Can get the miner data, with the txs that the pool has for the next block
    def test_get_miner_data(self) -> None:
        with FakeRawRpcServer() as server:
            result: dict[str, Any] = {
                "status": "OK", "major_version": 16, "height": 10, "prev_id": HASH, "seed_hash": "b" * 64, "difficulty": "0x5",
                "median_weight": 300000, "already_generated_coins": 12345,
                "tx_backlog": [{"id": "c" * 64, "weight": 1500, "fee": 30000}, {"id": "d" * 64, "weight": 2500, "fee": 40000}]
            }
            server.set_response("/json_rpc", _json_rpc(result))
            data = MoneroDaemonRpc(server.uri).get_miner_data()
        assert data.height == 10
        assert [(tx.hash, tx.weight, tx.fee) for tx in data.tx_pool_backlog] == [("c" * 64, 1500, 30000), ("d" * 64, 2500, 40000)]
        assert all(tx.in_tx_pool is True and tx.is_confirmed is False and tx.num_confirmations == 0 for tx in data.tx_pool_backlog)

    # Can get the sync info of a daemon that is syncing, with the spans of blocks that it is downloading
    def test_get_sync_info_with_spans(self) -> None:
        with FakeRawRpcServer() as server:
            result: dict[str, Any] = {
                "status": "OK", "height": 10, "target_height": 20, "next_needed_pruning_seed": 0, "overview": "[]",
                "peers": [{"info": _peer(1)}],
                "spans": [{"connection_id": "e" * 32, "nblocks": 5, "rate": 6, "remote_address": "1.2.3.4:18080", "size": 7, "speed": 8,
                           "start_block_height": 9}]
            }
            server.set_response("/json_rpc", _json_rpc(result))
            info = MoneroDaemonRpc(server.uri).get_sync_info()
        assert (info.height, info.target_height) == (10, 20)
        assert len(info.peers) == 1
        assert len(info.spans) == 1
        span = info.spans[0]
        assert (span.connection_id, span.num_blocks, span.remote_address) == ("e" * 32, 5, "1.2.3.4:18080")
        assert (span.rate, span.speed, span.size, span.start_height) == (6, 8, 7, 9)

    # Can get the connections of a daemon with each type of address
    # TODO monero-cpp: the code has Tor as 3 and I2P as 4, and its own comment says that epee has them the other way
    @pytest.mark.parametrize("number, expected", [
        (0, MoneroConnectionType.INVALID), (1, MoneroConnectionType.IPV4), (2, MoneroConnectionType.IPV6), (3, MoneroConnectionType.TOR),
        (4, MoneroConnectionType.I2P)
    ])
    def test_get_peers_address_type(self, number: int, expected: MoneroConnectionType) -> None:
        with FakeRawRpcServer() as server:
            server.set_response("/json_rpc", _json_rpc({"status": "OK", "connections": [_peer(number)]}))
            peers = MoneroDaemonRpc(server.uri).get_peers()
        assert len(peers) == 1
        assert peers[0].connection_type == expected
        assert peers[0].address == "1.2.3.4:18080"
        assert peers[0].is_online is True

    # Can raise an error for a type of address that the daemon does not have
    def test_get_peers_address_type_not_valid(self) -> None:
        with FakeRawRpcServer() as server:
            server.set_response("/json_rpc", _json_rpc({"status": "OK", "connections": [_peer(5)]}))
            with pytest.raises(MoneroError) as exc_info:
                MoneroDaemonRpc(server.uri).get_peers()
        assert str(exc_info.value) == "Invalid RPC peer type, expected 0-4: 5"

    # Can get the peers that a daemon knows, and the ones that it saw but are offline
    def test_get_known_peers(self) -> None:
        with FakeRawRpcServer() as server:
            server.set_response("/get_peer_list", {"status": "OK", "white_list": [_peer(1, "1")], "gray_list": [_peer(2, "2")]})
            peers = MoneroDaemonRpc(server.uri).get_known_peers()
        assert [(p.port, p.is_online) for p in peers] == [(1, True), (2, False)]

    # Can get the public nodes, and which ones are offline
    def test_get_public_peers(self) -> None:
        with FakeRawRpcServer() as server:
            server.set_response("/get_public_nodes", {"status": "OK", "white": [_peer(1, "1")], "gray": [_peer(2, "2")]})
            peers = MoneroDaemonRpc(server.uri).get_public_peers()
        assert [(p.port, p.is_online) for p in peers] == [(1, True), (2, False)]

    # Can get the stats of a pool that has no tx, with no value for the ones that do not apply
    def test_get_tx_pool_stats_with_no_txs(self) -> None:
        with FakeRawRpcServer() as server:
            server.set_response("/get_transaction_pool_stats", {"status": "OK", "pool_stats": {
                "bytes_max": 0, "bytes_med": 0, "bytes_min": 0, "bytes_total": 0, "fee_total": 0, "histo_98pc": 0, "num_10m": 0,
                "num_double_spends": 0, "num_failing": 0, "num_not_relayed": 0, "oldest": 0, "txs_total": 0
            }})
            stats = MoneroDaemonRpc(server.uri).get_tx_pool_stats()
        assert stats.num_txs == 0
        assert stats.bytes_min is None
        assert stats.bytes_max is None
        assert stats.bytes_med is None
        assert stats.histo98pc is None
        assert stats.oldest_timestamp is None

    # Can get the network of a daemon
    @pytest.mark.parametrize("nettype, expected", [
        ("mainnet", MoneroNetworkType.MAINNET), ("testnet", MoneroNetworkType.TESTNET), ("stagenet", MoneroNetworkType.STAGENET),
        ("fakechain", MoneroNetworkType.MAINNET)
    ])
    def test_get_info_network_type(self, nettype: str, expected: MoneroNetworkType) -> None:
        with FakeRawRpcServer() as server:
            server.set_response("/json_rpc", _json_rpc({"status": "OK", "nettype": nettype, "height": 10}))
            info = MoneroDaemonRpc(server.uri).get_info()
        assert info.network_type == expected

    # Can tell which txs of the pool failed: the ones that have a height or a hash of a block where they failed
    def test_get_tx_pool_failed_txs(self) -> None:
        with FakeRawRpcServer() as server:
            server.set_response("/get_transaction_pool", {"status": "OK", "transactions": [
                _pool_tx(id_hash="1" * 64),
                _pool_tx(id_hash="2" * 64, last_failed_height=5, last_failed_id_hash="e" * 64),
                _pool_tx(id_hash="3" * 64, last_failed_id_hash="f" * 64)
            ]})
            txs = {tx.hash: tx for tx in MoneroDaemonRpc(server.uri).get_tx_pool()}
        assert txs["1" * 64].is_failed is False
        assert txs["2" * 64].is_failed is True
        assert txs["2" * 64].last_failed_height == 5
        assert txs["2" * 64].last_failed_hash == "e" * 64
        assert txs["3" * 64].is_failed is True
        assert txs["3" * 64].last_failed_hash == "f" * 64
        assert all(tx.in_tx_pool is True and tx.is_confirmed is False for tx in txs.values())

    # Can get the signatures of a tx of the first version
    def test_get_tx_pool_tx_signatures(self) -> None:
        with FakeRawRpcServer() as server:
            server.set_response("/get_transaction_pool", {"status": "OK", "transactions": [
                _pool_tx(tx_json={"version": 1, "signatures": ["s" * 128, "t" * 128]})
            ]})
            txs = MoneroDaemonRpc(server.uri).get_tx_pool()
        assert [list(tx.signatures) for tx in txs] == [["s" * 128, "t" * 128]]

    # Can tell that a tx is not confirmed when the daemon gives its time as its height, as it does for the ones of the pool
    def test_get_tx_in_the_pool_with_a_height_that_is_a_time(self) -> None:
        with FakeRawRpcServer() as server:
            tx: dict[str, Any] = {
                "tx_hash": HASH, "in_pool": True, "block_height": 1700000000, "block_timestamp": 1700000000, "as_hex": "00",
                "as_json": _pool_tx()["tx_json"], "double_spend_seen": False, "relayed": True
            }
            server.set_response("/get_transactions", {"status": "OK", "txs": [tx]})
            result = MoneroDaemonRpc(server.uri).get_tx(HASH)
        assert result is not None
        assert result.is_confirmed is False
        assert result.in_tx_pool is True
        assert result.block is None

    #endregion
