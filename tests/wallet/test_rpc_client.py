from __future__ import annotations

import logging
import sys

from time import monotonic, sleep  # the polls of the tests are waited for with them
from typing import Any, Iterator
from typing_extensions import override

import pytest
from monero import (
    MoneroAccount, MoneroError, MoneroOutputWallet, MoneroRpcError, MoneroSubaddress, MoneroTxConfig, MoneroTxPriority, MoneroTxQuery,
    MoneroWalletConfig, MoneroWalletListener, MoneroWalletRpc
)

from utils import BaseTestClass, FakeWalletRpcServer
from utils.fake_method_rpc_server import FakeMethodRpcServer

logger: logging.Logger = logging.getLogger("TestMoneroWalletRpcClient")

ADDRESS: str = "4" + "A" * 94

# the codes of the errors of monero-wallet-rpc (wallet_rpc_server_error_codes.h)
CODE_UNKNOWN_ERROR: int = -1
CODE_WATCH_ONLY: int = -29
CODE_ATTRIBUTE_NOT_FOUND: int = -45


def _accounts(*indices: int) -> dict[str, Any]:
    """The result of `get_accounts` of a wallet that has the accounts with these indices."""
    return {
        "subaddress_accounts": [
            {"account_index": index, "balance": 0, "unlocked_balance": 0, "base_address": ADDRESS, "label": f"account {index}", "tag": ""}
            for index in indices
        ],
        "total_balance": 0,
        "total_unlocked_balance": 0
    }


def _transfer(kind: str, tx_hash: str, amount: int) -> dict[str, Any]:
    """A transfer of `get_transfers`, in or out, that is in a block and still locked."""
    transfer: dict[str, Any] = {
        "address": ADDRESS, "amount": amount, "confirmations": 1, "double_spend_seen": False, "fee": 0 if kind == "in" else 1000, "height": 103,
        "locked": True, "note": "", "payment_id": "0000000000000000", "subaddr_index": {"major": 0, "minor": 0},
        "subaddr_indices": [{"major": 0, "minor": 0}], "suggested_confirmations_threshold": 1, "timestamp": 1700000000, "txid": tx_hash,
        "type": kind, "unlock_time": 0
    }
    if kind == "out":
        transfer["destinations"] = [{"address": ADDRESS, "amount": amount}]
    return transfer


def _sweep_result(tx_hash: str) -> dict[str, Any]:
    """The result of `sweep_all` that made one tx."""
    return {
        "amount_list": [1000], "fee_list": [10], "multisig_txset": "", "unsigned_txset": "", "weight_list": [1500],
        "spent_key_images_list": [{"key_images": ["e" * 64]}], "tx_hash_list": [tx_hash], "tx_key_list": ["f" * 64],
        "tx_blob_list": ["00"], "tx_metadata_list": ["00"]
    }


def _balance(*unlocked: int) -> dict[str, Any]:
    """The result of `get_balance` of an account that has a subaddress for each of the unlocked balances."""
    return {
        "balance": sum(unlocked), "unlocked_balance": sum(unlocked), "multisig_import_needed": False,
        "per_subaddress": [
            {
                "account_index": 0, "address_index": index, "address": ADDRESS, "balance": value, "unlocked_balance": value, "label": "",
                "num_unspent_outputs": 1
            }
            for index, value in enumerate(unlocked)
        ]
    }


def _addresses(count: int) -> dict[str, Any]:
    """The result of `get_address` of an account that has this many subaddresses."""
    return {
        "address": ADDRESS,
        "addresses": [{"address": ADDRESS, "address_index": index, "label": "", "used": True} for index in range(count)]
    }


class _RaisingListener(MoneroWalletListener):
    """Listener that fails each time that it is notified."""

    def __init__(self) -> None:
        super().__init__()
        self.blocks: int = 0
        self.balances: int = 0
        self.received: int = 0
        self.spent: int = 0

    @override
    def on_new_block(self, height: int) -> None:
        self.blocks += 1
        raise RuntimeError("listener failed")

    @override
    def on_balances_changed(self, new_balance: int, new_unlocked_balance: int) -> None:
        self.balances += 1
        raise RuntimeError("listener failed")

    @override
    def on_output_received(self, output: MoneroOutputWallet) -> None:
        self.received += 1
        raise RuntimeError("listener failed")

    @override
    def on_output_spent(self, output: MoneroOutputWallet) -> None:
        self.spent += 1
        raise RuntimeError("listener failed")


def _sync_with_listener(wallet: MoneroWalletRpc, listener: MoneroWalletListener) -> None:
    """Sync every 20 ms and tell the listener, in the order that has the poller use that period from its first poll."""
    # TODO monero-cpp: a new period does not wake a poller that is waiting. add_listener() starts it with the default one of 20 s, and when
    # its first poll ends before start_syncing() has set the new one, the next poll is 20 s later. Fixed there, the order does not matter
    wallet.start_syncing(20)
    wallet.add_listener(listener)


@pytest.fixture
def unraisable() -> Iterator[list[sys.UnraisableHookArgs]]:
    """The exceptions of the listeners, which the poller reports to sys.unraisablehook and these tests expect."""
    reported: list[sys.UnraisableHookArgs] = []
    previous = sys.unraisablehook
    sys.unraisablehook = reported.append
    try:
        yield reported
    finally:
        sys.unraisablehook = previous


@pytest.mark.unit
class TestMoneroWalletRpcClient(BaseTestClass):
    """Wallet rpc client unit tests, on a local rpc server that answers with the responses that the tests set: the ones that a wallet rpc
    server gives when it has nothing to report or something wrong, which the one of the integration tests does not."""

    #region Tests

    # Can refuse to create a wallet from a seed and from keys at the same time
    def test_create_wallet_with_seed_and_keys(self) -> None:
        with FakeMethodRpcServer() as server:
            config: MoneroWalletConfig = MoneroWalletConfig(path="wallet", password="password", seed="seed", primary_address=ADDRESS)
            with pytest.raises(MoneroError) as exc_info:
                MoneroWalletRpc(server.uri).create_wallet(config)
            assert server.methods == []
        assert str(exc_info.value) == "Wallet can be initialized with a seed or keys but not both"

    # Can raise the error of a server that cannot create a wallet from keys, as the one of a wallet that exists
    def test_create_wallet_from_keys_that_exists(self) -> None:
        with FakeMethodRpcServer() as server:
            server.set_method_error("generate_from_keys", CODE_UNKNOWN_ERROR, "Wallet already exists.")
            config: MoneroWalletConfig = MoneroWalletConfig(
                path="wallet", password="password", primary_address=ADDRESS, private_view_key="b" * 64, private_spend_key="c" * 64
            )
            with pytest.raises(MoneroRpcError) as exc_info:
                MoneroWalletRpc(server.uri).create_wallet(config)
        assert str(exc_info.value) == "Wallet already exists: wallet"

    # Can raise the error of a server that cannot create a wallet from keys for another reason, as it is
    def test_create_wallet_from_keys_error(self) -> None:
        with FakeMethodRpcServer() as server:
            server.set_method_error("generate_from_keys", CODE_UNKNOWN_ERROR, "Failed to generate")
            config: MoneroWalletConfig = MoneroWalletConfig(
                path="wallet", password="password", primary_address=ADDRESS, private_view_key="b" * 64, private_spend_key="c" * 64
            )
            with pytest.raises(MoneroRpcError) as exc_info:
                MoneroWalletRpc(server.uri).create_wallet(config)
        assert str(exc_info.value) == "Failed to generate"

    # Can stop the wallet rpc server
    def test_stop(self) -> None:
        with FakeMethodRpcServer() as server:
            server.set_method("stop_wallet", {})
            MoneroWalletRpc(server.uri).stop()
            assert "stop_wallet" in server.methods

    # Can rescan the blockchain
    def test_rescan_blockchain(self) -> None:
        with FakeMethodRpcServer() as server:
            server.set_method("rescan_blockchain", {})
            MoneroWalletRpc(server.uri).rescan_blockchain()
            assert "rescan_blockchain" in server.methods

    # Can raise an error for an account that the wallet does not have
    def test_get_account_that_does_not_exist(self) -> None:
        with FakeMethodRpcServer() as server:
            server.set_method("get_accounts", _accounts(0, 1))
            wallet: MoneroWalletRpc = MoneroWalletRpc(server.uri)
            assert wallet.get_account(1).index == 1
            with pytest.raises(MoneroError) as exc_info:
                wallet.get_account(5)
        assert str(exc_info.value) == "Account with index 5 does not exist"

    # Can tell if a wallet is view only from the error of the server, and raise the other errors
    def test_is_view_only(self) -> None:
        with FakeMethodRpcServer() as server:
            wallet: MoneroWalletRpc = MoneroWalletRpc(server.uri)

            server.set_method("query_key", {"key": "words"})
            assert wallet.is_view_only() is False

            server.set_method_error("query_key", CODE_WATCH_ONLY, "The wallet is watch-only. Cannot retrieve seed.")
            assert wallet.is_view_only() is True

            server.set_method_error("query_key", CODE_UNKNOWN_ERROR, "The wallet is non-deterministic. Cannot display seed.")
            assert wallet.is_view_only() is False

            server.set_method_error("query_key", -13, "No wallet file")
            with pytest.raises(MoneroRpcError) as exc_info:
                wallet.is_view_only()
        assert exc_info.value.code == -13

    # Can get an attribute that the wallet has, none for one that it does not have, and raise the other errors
    def test_get_attribute(self) -> None:
        with FakeMethodRpcServer() as server:
            wallet: MoneroWalletRpc = MoneroWalletRpc(server.uri)

            server.set_method("get_attribute", {"value": "stored"})
            assert wallet.get_attribute("key") == "stored"

            server.set_method_error("get_attribute", CODE_ATTRIBUTE_NOT_FOUND, "Attribute not found")
            assert wallet.get_attribute("key") is None

            server.set_method_error("get_attribute", CODE_UNKNOWN_ERROR, "Failed")
            with pytest.raises(MoneroRpcError) as exc_info:
                wallet.get_attribute("key")
        assert exc_info.value.code == CODE_UNKNOWN_ERROR

    # Can refuse to fetch the txs that are in the pool and confirmed
    def test_get_txs_in_the_pool_and_confirmed(self) -> None:
        with FakeMethodRpcServer() as server:
            with pytest.raises(MoneroError) as exc_info:
                MoneroWalletRpc(server.uri).get_txs(MoneroTxQuery(is_confirmed=True, in_tx_pool=True))
            assert "get_transfers" not in server.methods
        assert str(exc_info.value) == "Cannot fetch pool transactions because it contradicts configuration"

    # Can ask the txs from the height 0, with that height as the minimum
    def test_get_txs_from_height_0(self) -> None:
        with FakeMethodRpcServer() as server:
            server.set_method("get_transfers", {})
            server.set_method("get_accounts", _accounts(0))
            MoneroWalletRpc(server.uri).get_txs(MoneroTxQuery(min_height=0))
            params: list[Any] = server.get_params("get_transfers")
        assert len(params) > 0
        assert all(p["min_height"] == 0 for p in params)

    # Can get the default priority of the fees, from the number that the server gives
    @pytest.mark.parametrize("number, priority", [
        (0, MoneroTxPriority.DEFAULT), (1, MoneroTxPriority.UNIMPORTANT), (2, MoneroTxPriority.NORMAL), (3, MoneroTxPriority.ELEVATED)
    ])
    def test_get_default_fee_priority(self, number: int, priority: MoneroTxPriority) -> None:
        with FakeMethodRpcServer() as server:
            server.set_method("get_default_fee_priority", {"priority": number})
            assert MoneroWalletRpc(server.uri).get_default_fee_priority() == priority

    # Can raise an error for a priority of the fees that is not one of the wallet, or that is missing
    @pytest.mark.parametrize("result", [{"priority": 4}, {"priority": -1}, {}])
    def test_get_default_fee_priority_not_valid(self, result: dict[str, Any]) -> None:
        with FakeMethodRpcServer() as server:
            server.set_method("get_default_fee_priority", result)
            with pytest.raises(MoneroError) as exc_info:
                MoneroWalletRpc(server.uri).get_default_fee_priority()
        assert str(exc_info.value) == "Could not get default fee priority"

    # Can raise an error for a response to a request for the height that has no height
    def test_get_height_without_height(self) -> None:
        with FakeMethodRpcServer() as server:
            server.set_method("get_height", {})
            with pytest.raises(MoneroError) as exc_info:
                MoneroWalletRpc(server.uri).get_height()
        assert str(exc_info.value) == "Invalid get_height response"

    # Can go on polling after a listener fails, and notify it again
    def test_poller_survives_a_failing_listener(self, unraisable: list[sys.UnraisableHookArgs]) -> None:
        listener: _RaisingListener = _RaisingListener()
        with FakeWalletRpcServer() as server:
            wallet: MoneroWalletRpc = MoneroWalletRpc(server.uri)
            _sync_with_listener(wallet, listener)
            try:
                deadline: float = monotonic() + 10
                while listener.blocks < 3 and monotonic() < deadline:
                    sleep(0.02)
            finally:
                wallet.remove_listener(listener)
                wallet.stop_syncing()
        assert listener.blocks >= 3, "The poller stopped after the first failure of the listener"
        assert unraisable and all(str(report.exc_value) == "listener failed" for report in unraisable)

    # Can go on polling after a listener fails to be told of the balances that change, and tell it again
    def test_poller_survives_a_failing_listener_of_balances(self, unraisable: list[sys.UnraisableHookArgs]) -> None:
        listener: _RaisingListener = _RaisingListener()
        with FakeMethodRpcServer() as server:
            server.set_method("auto_refresh", {})
            server.set_method("get_height", {"height": 100})
            server.set_method("get_transfers", {})
            server.set_method("incoming_transfers", {})
            # a balance that is another at each request, and enough of them for all the requests that the poller makes while the test waits
            results: list[dict[str, Any]] = []
            for balance in range(10, 6010):
                result: dict[str, Any] = _accounts(0)
                result["total_balance"] = result["total_unlocked_balance"] = balance
                result["subaddress_accounts"][0]["balance"] = result["subaddress_accounts"][0]["unlocked_balance"] = balance
                results.append(result)
            server.set_method_sequence("get_accounts", results)
            wallet: MoneroWalletRpc = MoneroWalletRpc(server.uri)
            _sync_with_listener(wallet, listener)
            try:
                deadline: float = monotonic() + 10
                while listener.balances < 3 and monotonic() < deadline:
                    sleep(0.02)
            finally:
                wallet.remove_listener(listener)
                wallet.stop_syncing()
        assert listener.balances >= 3, "The poller stopped after the first failure of the listener"
        assert unraisable and all(str(report.exc_value) == "listener failed" for report in unraisable)

    # Can go on polling after a listener fails to be told of the outputs that the wallet receives and spends
    def test_poller_survives_a_failing_listener_of_outputs(self, unraisable: list[sys.UnraisableHookArgs]) -> None:
        listener: _RaisingListener = _RaisingListener()
        with FakeMethodRpcServer() as server:
            server.set_method("auto_refresh", {})
            server.set_method("get_height", {"height": 103})
            server.set_method("get_accounts", _accounts(0))
            server.set_method("incoming_transfers", {})
            # nothing in the first requests, which the poller takes as what the wallet has, and then two txs that it did not have
            appears: dict[str, Any] = {"in": [_transfer("in", "a" * 64, 1000)], "out": [_transfer("out", "b" * 64, 500)]}
            nothing: dict[str, Any] = {}
            server.set_method_sequence("get_transfers", [nothing] * 8 + [appears])
            wallet: MoneroWalletRpc = MoneroWalletRpc(server.uri)
            _sync_with_listener(wallet, listener)
            try:
                deadline: float = monotonic() + 10
                while (listener.received < 1 or listener.spent < 1) and monotonic() < deadline:
                    sleep(0.02)
            finally:
                wallet.remove_listener(listener)
                wallet.stop_syncing()
        assert listener.received >= 1, "The wallet did not tell of the output that it received"
        assert listener.spent >= 1, "The wallet did not tell of the output that it spent"
        assert unraisable and all(str(report.exc_value) == "listener failed" for report in unraisable)

    # Can raise an error for a response to a request for a payment uri that has no uri
    def test_get_payment_uri_without_uri(self) -> None:
        with FakeMethodRpcServer() as server:
            server.set_method("make_uri", {})
            with pytest.raises(MoneroError) as exc_info:
                MoneroWalletRpc(server.uri).get_payment_uri(MoneroTxConfig(address=ADDRESS, amount=1))
        assert str(exc_info.value) == "Could not deserialize payment uri"

    # Can add an entry to the address book, and raise an error for a response that has no index for it
    def test_add_address_book_entry(self) -> None:
        with FakeMethodRpcServer() as server:
            wallet: MoneroWalletRpc = MoneroWalletRpc(server.uri)
            server.set_method("add_address_book", {"index": 3})
            assert wallet.add_address_book_entry(ADDRESS, "description") == 3
            server.set_method("add_address_book", {})
            with pytest.raises(MoneroError) as exc_info:
                wallet.add_address_book_entry(ADDRESS, "description")
        assert str(exc_info.value) == "Could not deserialize address book entry index"

    # Can get the entries of the address book, with their payment ids
    def test_get_address_book_entries(self) -> None:
        with FakeMethodRpcServer() as server:
            book: dict[str, Any] = {"entries": [
                {"index": 0, "address": ADDRESS, "description": "first", "payment_id": "0123456789abcdef"},
                {"index": 1, "address": ADDRESS, "description": "second"}
            ]}
            server.set_method("get_address_book", book)
            entries = MoneroWalletRpc(server.uri).get_address_book_entries()
        assert [(e.index, e.description) for e in entries] == [(0, "first"), (1, "second")]
        assert entries[0].payment_id == "0123456789abcdef"

    # Can raise an error for a response to a request for a reserve proof that has no signature
    def test_get_reserve_proof_without_signature(self) -> None:
        with FakeMethodRpcServer() as server:
            server.set_method("get_reserve_proof", {})
            with pytest.raises(MoneroError) as exc_info:
                MoneroWalletRpc(server.uri).get_reserve_proof_wallet("message")
        assert str(exc_info.value) == "Invalid reserve proof response"

    # Can ask for a tx with each priority of the fees
    @pytest.mark.parametrize("priority, number", [
        (MoneroTxPriority.DEFAULT, 0), (MoneroTxPriority.UNIMPORTANT, 1), (MoneroTxPriority.NORMAL, 2), (MoneroTxPriority.ELEVATED, 3)
    ])
    def test_create_tx_priority(self, priority: MoneroTxPriority, number: int) -> None:
        with FakeMethodRpcServer() as server:
            wallet: MoneroWalletRpc = MoneroWalletRpc(server.uri)
            with pytest.raises(MoneroError):
                wallet.create_tx(MoneroTxConfig(account_index=0, address=ADDRESS, amount=1, priority=priority))
            params: list[Any] = server.get_params("transfer")
        assert len(params) == 1
        assert params[0]["priority"] == number

    # Can get the txs that failed
    def test_get_failed_txs(self) -> None:
        with FakeMethodRpcServer() as server:
            server.set_method("get_accounts", _accounts(0))
            server.set_method("get_transfers", {"failed": [_transfer("failed", "c" * 64, 700)]})
            txs = MoneroWalletRpc(server.uri).get_txs(MoneroTxQuery(is_failed=True))
        assert [tx.hash for tx in txs] == ["c" * 64]
        assert txs[0].is_failed is True
        assert txs[0].is_confirmed is False

    # Can raise an error for a transfer of a type that the wallet does not have
    def test_get_txs_of_a_type_that_is_not_known(self) -> None:
        with FakeMethodRpcServer() as server:
            server.set_method("get_accounts", _accounts(0))
            server.set_method("get_transfers", {"in": [_transfer("other", "d" * 64, 700)]})
            with pytest.raises(MoneroError) as exc_info:
                MoneroWalletRpc(server.uri).get_txs()
        assert str(exc_info.value) == "Unrecognized transfer type: other"

    @staticmethod
    def _sweep(server: FakeMethodRpcServer, each_subaddress: bool) -> tuple[int, list[Any]]:
        """Sweep an account whose subaddresses 0 and 2 have an unlocked balance, and the 1 has none, and give the txs that the wallet made
        and the parameters of the requests that it sent."""
        accounts: dict[str, Any] = _accounts(0)
        accounts["subaddress_accounts"][0]["balance"] = accounts["subaddress_accounts"][0]["unlocked_balance"] = 30
        server.set_method("get_accounts", accounts)
        server.set_method("get_balance", _balance(10, 0, 20))
        addresses: dict[str, Any] = {"address": ADDRESS, "addresses": [
            {"address": ADDRESS, "address_index": index, "label": "", "used": True} for index in range(3)
        ]}
        server.set_method("get_address", addresses)
        server.set_method("sweep_all", _sweep_result("a" * 64))
        txs = MoneroWalletRpc(server.uri).sweep_unlocked(MoneroTxConfig(address=ADDRESS, sweep_each_subaddress=each_subaddress, relay=False))
        return len(txs), server.get_params("sweep_all")

    # Can sweep the subaddresses of an account that have an unlocked balance, in a request for all of them
    def test_sweep_unlocked(self) -> None:
        with FakeMethodRpcServer() as server:
            count, params = self._sweep(server, False)
        assert [p["subaddr_indices"] for p in params] == [[0, 2]]
        assert count == 1

    # Can sweep each subaddress that has an unlocked balance, in a request of its own
    @pytest.mark.xfail(
        reason="TODO monero-cpp: sweep_unlocked() sets sweep_each_subaddress to false in the copy of the config, and then looks at the "
        "copy and not at the config, so it never sweeps each subaddress (monero_wallet_rpc.cpp, and monero_wallet_full.cpp)", strict=True
    )
    def test_sweep_each_subaddress(self) -> None:
        with FakeMethodRpcServer() as server:
            count, params = self._sweep(server, True)
        assert [p["subaddr_indices"] for p in params] == [[0], [2]]
        assert count == 2

    # Can get the balances of the wallet, of an account and of a subaddress
    def test_get_balances(self) -> None:
        with FakeMethodRpcServer() as server:
            accounts: dict[str, Any] = _accounts(0, 1)
            for account, balance, unlocked in zip(accounts["subaddress_accounts"], (30, 5), (20, 5)):
                account["balance"] = balance
                account["unlocked_balance"] = unlocked
            server.set_method("get_accounts", accounts)
            # the response for an account, then the one for a subaddress, which only has it
            server.set_method_sequence("get_balance", [_balance(7, 3), _balance(3)])
            wallet: MoneroWalletRpc = MoneroWalletRpc(server.uri)

            # the wallet is the sum of its accounts, from the list of the accounts
            balances: MoneroSubaddress = wallet.get_balances()
            assert (balances.balance, balances.unlocked_balance) == (35, 25)
            assert server.methods == ["get_accounts"]

            balances = wallet.get_balances(0)
            assert (balances.balance, balances.unlocked_balance) == (10, 10)
            balances = wallet.get_balances(account_idx=0, subaddress_idx=1)
            assert (balances.balance, balances.unlocked_balance) == (3, 3)
            params: list[Any] = server.get_params("get_balance")
            assert [(p["account_index"], p.get("address_indices")) for p in params] == [(0, None), (0, [1])]

    # Can raise an error for the balances of a subaddress without its account
    def test_get_balances_of_a_subaddress_without_account(self) -> None:
        with FakeMethodRpcServer() as server:
            with pytest.raises(MoneroError) as exc_info:
                MoneroWalletRpc(server.uri).get_balances(subaddress_idx=1)
            assert server.methods == []
        assert str(exc_info.value) == "Must provide account index with subaddress index"

    # Can skip the request of the balances of the subaddresses of an account
    def test_get_subaddresses_skip_balances(self) -> None:
        with FakeMethodRpcServer() as server:
            server.set_method("get_address", _addresses(3))
            server.set_method("get_balance", _balance(10, 0, 20))
            wallet: MoneroWalletRpc = MoneroWalletRpc(server.uri)

            subaddresses: list[MoneroSubaddress] = list(wallet.get_subaddresses(0, [], True))
            assert server.methods == ["get_address"]
            assert [subaddress.index for subaddress in subaddresses] == [0, 1, 2]
            assert [subaddress.balance for subaddress in subaddresses] == [None, None, None]

            # as keywords, and without skipping them
            subaddresses = list(wallet.get_subaddresses(account_idx=0, subaddress_indices=[], skip_balances=False))
            assert server.methods == ["get_address", "get_address", "get_balance"]
            assert [subaddress.balance for subaddress in subaddresses] == [10, 0, 20]

    # Can skip the request of the balances of the subaddresses of an account that it gets
    def test_get_account_skip_balances(self) -> None:
        with FakeMethodRpcServer() as server:
            server.set_method("get_accounts", _accounts(0))
            server.set_method("get_address", _addresses(2))
            server.set_method("get_balance", _balance(4, 6))
            wallet: MoneroWalletRpc = MoneroWalletRpc(server.uri)

            account: MoneroAccount = wallet.get_account(0, True, True)
            assert "get_balance" not in server.methods
            assert [subaddress.balance for subaddress in account.subaddresses] == [None, None]

            account = wallet.get_account(0, True, skip_balances=False)
            assert "get_balance" in server.methods
            assert [subaddress.balance for subaddress in account.subaddresses] == [4, 6]

    # Can skip the request of the balances of the subaddresses of the accounts that it gets
    def test_get_accounts_skip_balances(self) -> None:
        with FakeMethodRpcServer() as server:
            server.set_method("get_accounts", _accounts(0, 1))
            server.set_method("get_address", _addresses(2))
            server.set_method("get_balance", _balance(4, 6))
            wallet: MoneroWalletRpc = MoneroWalletRpc(server.uri)

            accounts: list[MoneroAccount] = list(wallet.get_accounts(True, "", True))
            assert "get_balance" not in server.methods
            assert [account.index for account in accounts] == [0, 1]
            assert [subaddress.balance for account in accounts for subaddress in account.subaddresses] == [None] * 4

            wallet.get_accounts(include_subaddresses=True, tag="", skip_balances=False)
            assert "get_balance" in server.methods

    # Can still get the accounts and the subaddresses with the overloads of the interface, which the ones with the balances do not hide
    def test_get_accounts_and_subaddresses_of_the_interface(self) -> None:
        with FakeMethodRpcServer() as server:
            server.set_method("get_accounts", _accounts(0, 1))
            server.set_method("get_address", _addresses(2))
            server.set_method("get_balance", _balance(1, 2))
            wallet: MoneroWalletRpc = MoneroWalletRpc(server.uri)
            assert [account.index for account in wallet.get_accounts()] == [0, 1]
            assert [account.index for account in wallet.get_accounts(True)] == [0, 1]
            assert [account.index for account in wallet.get_accounts("")] == [0, 1]
            assert [account.index for account in wallet.get_accounts(True, "")] == [0, 1]
            assert wallet.get_account(1).index == 1
            assert wallet.get_account(1, True).index == 1
            assert len(wallet.get_subaddresses(0)) == 2
            assert len(wallet.get_subaddresses(0, [0, 1])) == 2

    #endregion
