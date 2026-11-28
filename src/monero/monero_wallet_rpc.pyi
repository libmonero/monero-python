import typing

from .monero_wallet import MoneroWallet
from .monero_wallet_config import MoneroWalletConfig
from .monero_rpc_connection import MoneroRpcConnection
from .ssl_options import SslOptions


class MoneroWalletRpc(MoneroWallet):
    """
    Implements a Monero wallet using `monero-wallet-rpc`_.

    Note: the listeners are notified by polling the server every sync period. The outputs of a tx are notified when it is in the
    pool, when it is confirmed and when it unlocks. monero-wallet-rpc does not return the inputs of a tx, nor the outputs of a tx in
    the pool: the spent outputs are notified as one input with the outgoing amount and the fee, and the outputs received by a tx in
    the pool as one output for each incoming transfer. The balance notifications include the txs in the pool.

    .. _monero-wallet-rpc: https://docs.getmonero.org/rpc-library/wallet-rpc/
    """

    @typing.overload
    def __init__(self, rpc_connection: MoneroRpcConnection) -> None:
        """
        Initialize a Monero wallet RPC.

        :param MoneroRpcConnection rpc_connection: Monero RPC connection.
        """
        ...

    @typing.overload
    def __init__(self, uri: str = '', username: str = '', password: str = '', proxy_uri: str = '', zmq_uri: str = '', timeout_ms: int | None = None) -> None:
        """
        Initialize a Monero wallet RPC.

        :param str uri: Connection uri.
        :param str username: Authentication connection username.
        :param str password: Authentication connection password.
        :param str proxy_uri: Connection proxy.
        :param str zmq_uri: RPC ZMQ uri.
        :param int|None timeout_ms: Connection timeout in milliseconds.
        """
        ...

    def create_wallet(self, config: MoneroWalletConfig) -> MoneroWalletRpc:
        """
        Create and open a wallet on the monero-wallet-rpc server.

        :param MoneroWalletConfig config: configures the wallet to create.
        :returns MoneroWalletRpc: this wallet.
        """
        ...

    def get_rpc_connection(self) -> MoneroRpcConnection | None:
        """
        Get the wallet's RPC connection.

        :returns MoneroRpcConnection | None: the wallet's rpc connection.
        """
        ...

    @typing.overload
    def open_wallet(self, config: MoneroWalletConfig) -> MoneroWalletRpc:
        """
        Open an existing wallet on the monero-wallet-rpc server.

        :param MoneroWalletConfig config: configures the wallet to open.
        :returns MoneroWalletRpc: this wallet.
        """
        ...

    @typing.overload
    def open_wallet(self, name: str, password: str) -> MoneroWalletRpc:
        """
        Open an existing wallet on the monero-wallet-rpc server.

        :param str name: is the name of the wallet file to open.
        :param str password: is the wallet's password.
        :returns MoneroWalletRpc: this wallet.
        """
        ...

    def stop(self) -> None:
        """Save and close the current wallet and stop the RPC server."""
        ...

    def set_poll_period_in_ms(self, period_ms: int) -> None:
        """
        Set the period between polls of the wallet for notifications.

        :param int period_ms: the poll period in milliseconds.
        """
        ...

    def get_seed_languages(self) -> list[str]:
        """
        Get all supported wallet seed languages.

        :returns list[str]: wallet's supported languages.
        """
        ...

    @typing.overload
    def set_daemon_connection(self, connection: MoneroRpcConnection | None, is_trusted: bool | None = None) -> None:
        """
        Set the wallet's daemon connection.

        :param MoneroRpcConnection|None connection: is the connection to set.
        :param bool|None is_trusted: indicates if daemon connection is trusted.
        """
        ...
    @typing.overload
    def set_daemon_connection(self, uri: str, username: str = '', password: str = '', proxy_uri: str = '', is_trusted: bool | None = None) -> None:
        """
        Set the wallet's daemon connection.

        :param str uri: is the connection to set.
        :param str username: is the username to authenticate with the daemon (optional).
        :param str password: is the password to authenticate with the daemon (optional).
        :param str proxy_uri: proxy for the connection (optional).
        :param bool|None is_trusted: indicates if daemon connection is trusted.
        """
        ...
    @typing.overload
    def set_daemon_connection(self, connection: MoneroRpcConnection | None, is_trusted: bool, ssl_options: SslOptions | None) -> None:
        """
        Set daemon connection.

        :param MoneroRpcConnection|None connection: rpc connection to set.
        :param bool is_trusted: set trusted daemon connection.
        :param SslOptions|None ssl_options: rpc connection SSL options.
        """
        ...
