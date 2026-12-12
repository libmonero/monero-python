from .monero_wallet import MoneroWallet
from .monero_wallet_config import MoneroWalletConfig
from .monero_network_type import MoneroNetworkType
from .monero_rpc_connection import MoneroRpcConnection


class MoneroWalletFull(MoneroWallet):
    """Monero wallet implementation which uses monero-project's wallet2."""

    @staticmethod
    def create_wallet(config: MoneroWalletConfig) -> MoneroWalletFull:
        """
        Create a new wallet with the given configuration.

        :param MoneroWalletConfig config: the wallet configuration.
        :returns MoneroWalletFull: reference to the wallet instance.
        :raises MoneroError: if the config has no network type, if a wallet already exists at its path, or if its values are not valid.
        """
        ...

    @staticmethod
    def get_default_ringdb_path(nettype: MoneroNetworkType) -> str:
        """
        Get the default ring database path for a given network type.

        :param MoneroNetworkType nettype: the network type.
        :returns str: the default ring database path.
        """
        ...

    @staticmethod
    def get_seed_languages() -> list[str]:
        """
        Get a list of available languages for the wallet's seed.

        :returns list[str]: the available languages for the wallet's seed.
        """
        ...

    @staticmethod
    def open_wallet(path: str, password: str, nettype: MoneroNetworkType, regtest: bool = False) -> MoneroWalletFull:
        """
        Open an existing wallet from disk.

        :param str path: is the path to the wallet file to open.
        :param str password: is the password of the wallet file to open.
        :param MoneroNetworkType nettype: is the wallet's network type.
        :param bool regtest: indicates if wallet to open is a regtest wallet (optional).
        :returns MoneroWalletFull: reference to the wallet instance.
        :raises MoneroError: if the wallet does not exist at `path`, if `password` is not right, or if the wallet is of another network than `nettype`.
        """
        ...

    @staticmethod
    def open_wallet_data(
        password: str,
        nettype: MoneroNetworkType,
        keys_data: bytes,
        cache_data: bytes,
        daemon_connection: MoneroRpcConnection | None = None,
        regtest: bool = False,
    ) -> MoneroWalletFull:
        """
        Open an in-memory wallet from existing data buffers.

        :param str password: is the password of the wallet file to open.
        :param MoneroNetworkType nettype: is the wallet's network type.
        :param bytes keys_data: contains the contents of the ".keys" file (`b""` to open without one).
        :param bytes cache_data: contents of the wallet cache file, no extension (`b""` for keys only).
        :param MoneroRpcConnection|None daemon_connection: is connection information to a daemon.
        :param bool regtest: indicates if wallet to open is a regtest wallet (optional).
        :returns MoneroWalletFull: reference to the wallet instance.
        """
        ...

    @staticmethod
    def wallet_exists(path: str) -> bool:
        """
        Indicates if a wallet exists at the given path.

        :param str path: is the path to check for a wallet.
        :returns bool: `True` if a wallet exists at the given path, `False` otherwise.
        """
        ...

    def request_shutdown(self) -> None:
        """
        Permanently cancel the requests to the daemon and the syncing, in preparation for `close()`, which does it first. It does
        nothing if the wallet is closed.

        The caller has to prevent new operations and keep the wallet alive until the active calls finish.
        """
        ...

    def get_cache_file_buffer(self) -> bytes:
        """
        Get wallet cache file without using filesystem.

        :returns bytes: Cache file buffer.
        """
        ...

    def get_keys_file_buffer(self, password: str, view_only: bool) -> bytes:
        """
        Get wallet keys file without using filesystem.

        :param str password: The wallet password.
        :param bool view_only: Get view-only keys.
        :returns bytes: Keys file buffer.
        """
        ...
