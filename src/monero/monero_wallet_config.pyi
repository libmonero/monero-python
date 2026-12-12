from typing_extensions import override

from .serializable_struct import SerializableStruct
from .monero_network_type import MoneroNetworkType
from .monero_rpc_connection import MoneroRpcConnection


class MoneroWalletConfig(SerializableStruct):
    """Configures a wallet to create."""

    account_lookahead: int | None
    """Account index look ahead."""
    is_multisig: bool | None
    """Indicates if the wallet is a multisignature wallet."""
    language: str | None
    """The wallet language."""
    network_type: MoneroNetworkType | None
    """The wallet network type."""
    password: str | None
    """The wallet password."""
    path: str | None
    """The wallet path on file system."""
    primary_address: str | None
    """The wallet standard address."""
    private_spend_key: str | None
    """The wallet private spend key."""
    private_view_key: str | None
    """The wallet private view key."""
    restore_height: int | None
    """The wallet restore height."""
    save_current: bool | None
    """Save the wallet."""
    seed: str | None
    """The wallet mnemonic."""
    seed_offset: str | None
    """The wallet custom seed offset."""
    server: MoneroRpcConnection | None
    """The wallet RPC connection."""
    is_trusted_daemon: bool | None
    """Indicates whether the configured daemon connection should be treated as trusted."""
    subaddress_lookahead: int | None
    """Subaddress index look ahead."""
    regtest: bool | None
    """Indicates if wallet is regtest."""

    @staticmethod
    def deserialize(config_json: str) -> MoneroWalletConfig:
        """
        Deserialize a Monero wallet config from a JSON string.

        :param str config_json: JSON string.
        :returns MoneroWalletConfig: The deserialized wallet config.
        :raises MoneroError: if `config_json` is not valid JSON. JSON of another shape is not checked.
        """
        ...

    def __init__(self, config: MoneroWalletConfig | None = None, *, path: str | None = None, password: str | None = None, network_type: MoneroNetworkType | None = None, server: MoneroRpcConnection | None = None, is_trusted_daemon: bool | None = None, seed: str | None = None, seed_offset: str | None = None, primary_address: str | None = None, private_view_key: str | None = None, private_spend_key: str | None = None, restore_height: int | None = None, language: str | None = None, save_current: bool | None = None, account_lookahead: int | None = None, subaddress_lookahead: int | None = None, is_multisig: bool | None = None, regtest: bool | None = None) -> None:
        """
        Initialize a wallet configuration, empty or as a copy of another one. The attributes that are given replace those values.

        :param MoneroWalletConfig|None config: the configuration to copy.
        :param str|None path: the wallet path on file system.
        :param str|None password: the wallet password.
        :param MoneroNetworkType|None network_type: the wallet network type.
        :param MoneroRpcConnection|None server: the wallet RPC connection.
        :param bool|None is_trusted_daemon: indicates whether the configured daemon connection should be treated as trusted.
        :param str|None seed: the wallet mnemonic.
        :param str|None seed_offset: the wallet custom seed offset.
        :param str|None primary_address: the wallet standard address.
        :param str|None private_view_key: the wallet private view key.
        :param str|None private_spend_key: the wallet private spend key.
        :param int|None restore_height: the wallet restore height.
        :param str|None language: the wallet language.
        :param bool|None save_current: save the wallet.
        :param int|None account_lookahead: account index look ahead.
        :param int|None subaddress_lookahead: subaddress index look ahead.
        :param bool|None is_multisig: indicates if the wallet is a multisignature wallet.
        :param bool|None regtest: indicates if wallet is regtest.
        """
        ...

    def copy(self) -> MoneroWalletConfig:
        """
        Copy this wallet config.

        :returns MoneroWalletConfig: Copy of the wallet config.
        """
        ...

    @override
    def __repr__(self) -> str:
        """
        Represent this config as its json, with the password, the seed, its offset, the private keys and the password of its
        server hidden.

        :returns str: e.g. `MoneroWalletConfig({"networkType":2,"path":"wallets/main","password":"***",...})`.
        """
        ...
