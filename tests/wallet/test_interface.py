import pytest
import logging

from typing import Optional
from typing_extensions import override

from monero import (
    MoneroAccountTag, MoneroError, MoneroMessageSignatureResult, MoneroSubaddress, MoneroSyncResult, MoneroTransfer,
    MoneroTransferQuery, MoneroTxWallet, MoneroWallet, MoneroWalletConfig, MoneroWalletKeys, MoneroWalletRpc
)

from utils import TestUtils, WalletUtils, BaseTestClass, WalletCall, WALLET_CALLS

logger: logging.Logger = logging.getLogger("TestMoneroWalletInterface")


# Test binding calls to MoneroWallet interface
@pytest.mark.unit
class TestMoneroWalletInterface(BaseTestClass):
    """Wallet interface binding calls unit tests."""

    @pytest.fixture(scope="class")
    @classmethod
    def wallet(cls) -> MoneroWallet:
        """Test wallet instance."""

        # only the instances of a subclass go through the trampoline, which calls MoneroWallet for what they do not override
        class DefaultWallet(MoneroWallet):
            pass

        return DefaultWallet()

    #region Tests

    # Test default language static property
    def test_default_language(self) -> None:
        assert MoneroWallet.DEFAULT_LANGUAGE is not None, "MoneroWallet.DEFAULT_LANGUAGE is None"
        assert MoneroWallet.DEFAULT_LANGUAGE == "English", f'Expected "English", got {MoneroWallet.DEFAULT_LANGUAGE}'

    # Can call every method of the interface: the ones that MoneroWallet does not implement itself are not supported
    @pytest.mark.not_supported
    @pytest.mark.parametrize("call", [call for call in WALLET_CALLS if not call.in_base], ids=str)
    def test_call(self, wallet: MoneroWallet, call: WalletCall) -> None:
        call(wallet)

    def test_relay_txs_none_tx_raises(self, wallet: MoneroWallet) -> None:
        with pytest.raises(RuntimeError) as exc_info:
            wallet.relay_txs([None]) # pyright: ignore[reportCallIssue, reportArgumentType]
        assert str(exc_info.value) == "Tx metadata is not initialized"

    def test_relay_txs_uninitialized_metadata_raises(self, wallet: MoneroWallet) -> None:
        tx: MoneroTxWallet = MoneroTxWallet()
        with pytest.raises(RuntimeError) as exc_info:
            wallet.relay_txs([tx])
        assert str(exc_info.value) == "Tx metadata is not initialized"

    def test_relay_txs_empty_metadata_raises(self, wallet: MoneroWallet) -> None:
        tx: MoneroTxWallet = MoneroTxWallet()
        tx.metadata = ""
        with pytest.raises(RuntimeError) as exc_info:
            wallet.relay_txs([tx])
        assert str(exc_info.value) == "Tx metadata is not initialized"

    # get_tx raises the errors of the wallet as monero errors, as the other methods do
    def test_get_tx_raises_monero_error(self, wallet: MoneroWallet) -> None:
        with pytest.raises(MoneroError, match="not supported"):
            wallet.get_tx("")

    # verify_message answers an invalid address with a bad signature
    def test_verify_message_invalid_address(self) -> None:
        wallet: MoneroWalletKeys = self._create_wallet_keys()
        try:
            result: MoneroMessageSignatureResult = wallet.verify_message("message", "invalid address", "signature")
            WalletUtils.test_message_signature_result(result, False)
        finally:
            wallet.close()

    # verify_message raises the other errors, which do not say anything about the signature
    def test_verify_message_raises_other_errors(self) -> None:
        wallet: MoneroWalletKeys = self._create_wallet_keys()
        address: str = wallet.get_primary_address()
        wallet.close()

        with pytest.raises(MoneroError, match="Wallet is closed"):
            wallet.verify_message("message", address, "signature")

    # The number of fetched blocks of a sync result is not limited to 16 bits
    def test_sync_result_num_blocks_fetched(self) -> None:
        result: MoneroSyncResult = MoneroSyncResult(100000, True)
        assert result.num_blocks_fetched == 100000
        assert result.received_money is True

    # The binding gets the value of an attribute, or None for a missing key, from the python override of get_attribute
    def test_get_attribute_override(self) -> None:
        class AttributeWallet(MoneroWallet):
            @override
            def get_attribute(self, key: str) -> str | None:
                return {"key": "value", "empty": ""}.get(key)

        wallet: MoneroWallet = AttributeWallet()

        assert MoneroWallet.get_attribute(wallet, "key") == "value"
        assert MoneroWallet.get_attribute(wallet, "empty") == ""
        assert MoneroWallet.get_attribute(wallet, "missing") is None

    # get_transfers takes the account and the subaddress by the names that the other methods use
    def test_get_transfers_by_account_and_subaddress(self) -> None:
        queries: list[tuple[Optional[int], Optional[int]]] = []

        class TransfersWallet(MoneroWallet):
            # the binding calls the override only with a query
            @override
            def get_transfers(self, query: MoneroTransferQuery) -> list[MoneroTransfer]: # pyright: ignore[reportIncompatibleMethodOverride]
                queries.append((query.account_index, query.subaddress_index))
                return []

        wallet: MoneroWallet = TransfersWallet()

        MoneroWallet.get_transfers(wallet, account_idx=1)
        MoneroWallet.get_transfers(wallet, account_idx=2, subaddress_idx=3)

        assert queries == [(1, None), (2, 3)]

    # set_daemon_connection takes the proxy as proxy_uri, also on the rpc wallet, which adds an overload of its own
    def test_set_daemon_connection_proxy_uri(self) -> None:
        proxies: list[str] = []

        class ConnectingWallet(MoneroWallet):
            @override
            def set_daemon_connection(self, uri: str, username: str = "", password: str = "", proxy_uri: str = "", is_trusted: Optional[bool] = None) -> None: # pyright: ignore[reportIncompatibleMethodOverride]
                proxies.append(proxy_uri)

        MoneroWallet.set_daemon_connection(ConnectingWallet(), uri="uri", proxy_uri="proxy")

        assert proxies == ["proxy"]
        assert "proxy_uri: str" in str(MoneroWalletRpc.set_daemon_connection.__doc__)

    # A python override of import_multisig_hex gets the refresh flag of the caller
    def test_import_multisig_hex_forwards_refresh_after_import(self) -> None:
        forwarded: list[bool] = []

        class MultisigWallet(MoneroWallet):
            @override
            def import_multisig_hex(self, multisig_hexes: list[str], refresh_after_import: bool = True) -> int:
                forwarded.append(refresh_after_import)
                return 42

        wallet: MoneroWallet = MultisigWallet()

        # the binding dispatches to the override through the trampoline
        assert MoneroWallet.import_multisig_hex(wallet, ["ab"], False) == 42
        assert MoneroWallet.import_multisig_hex(wallet, ["cd"], True) == 42
        assert MoneroWallet.import_multisig_hex(wallet, ["ef"]) == 42
        assert MoneroWallet.import_multisig_hex(wallet, multisig_hexes=["gh"], refresh_after_import=False) == 42
        assert forwarded == [False, True, True, False]

    # The binding calls the python overrides of the path, the syncing and the account tags
    def test_path_syncing_and_account_tags_overrides(self) -> None:
        calls: list[tuple[object, ...]] = []

        class TaggedWallet(MoneroWallet):
            @override
            def get_path(self) -> str:
                return "path"

            @override
            def stop_syncing(self) -> None:
                calls.append(("stop_syncing",))

            @override
            def tag_accounts(self, tag: str, account_indices: list[int]) -> None:
                calls.append(("tag_accounts", tag, list(account_indices)))

            @override
            def untag_accounts(self, account_indices: list[int]) -> None:
                calls.append(("untag_accounts", list(account_indices)))

            @override
            def get_account_tags(self) -> list[MoneroAccountTag]:
                return [MoneroAccountTag("tag", "label", [1])]

            @override
            def set_account_tag_label(self, tag: str, label: str) -> None:
                calls.append(("set_account_tag_label", tag, label))

        wallet: MoneroWallet = TaggedWallet()

        assert MoneroWallet.get_path(wallet) == "path"
        MoneroWallet.stop_syncing(wallet)
        MoneroWallet.tag_accounts(wallet, "tag", [0, 1])
        MoneroWallet.untag_accounts(wallet, [1])
        MoneroWallet.set_account_tag_label(wallet, "tag", "label")
        tags: list[MoneroAccountTag] = MoneroWallet.get_account_tags(wallet)

        assert [tag.label for tag in tags] == ["label"]
        assert calls == [
            ("stop_syncing",),
            ("tag_accounts", "tag", [0, 1]),
            ("untag_accounts", [1]),
            ("set_account_tag_label", "tag", "label")
        ]

    # get_subaddress gets the subaddress from the override of get_subaddresses
    def test_get_subaddress_uses_get_subaddresses(self) -> None:
        class SubaddressWallet(MoneroWallet):
            @override
            def get_subaddresses(self, account_idx: int, subaddress_indices: Optional[list[int]] = None) -> list[MoneroSubaddress]:
                assert subaddress_indices is not None
                result: list[MoneroSubaddress] = []
                # the wallet has no subaddress of an index above 0
                if list(subaddress_indices) == [0]:
                    subaddress: MoneroSubaddress = MoneroSubaddress()
                    subaddress.account_index = account_idx
                    subaddress.index = 0
                    result.append(subaddress)
                return result

        wallet: MoneroWallet = SubaddressWallet()

        assert wallet.get_subaddress(2, 0).account_index == 2

        with pytest.raises(MoneroError, match="Subaddress is not initialized"):
            wallet.get_subaddress(2, 1)

    #endregion

    @staticmethod
    def _create_wallet_keys() -> MoneroWalletKeys:
        config: MoneroWalletConfig = MoneroWalletConfig()
        config.network_type = TestUtils.NETWORK_TYPE
        return MoneroWalletKeys.create_wallet_random(config)
