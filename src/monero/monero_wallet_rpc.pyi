import typing

from .monero_account import MoneroAccount
from .monero_subaddress import MoneroSubaddress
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
        :raises MoneroError: if the server does not answer.
        :raises MoneroRpcError: if the server answers with an error.
        """
        ...

    def get_rpc_connection(self) -> MoneroRpcConnection | None:
        """
        Get the wallet's RPC connection.

        :returns MoneroRpcConnection | None: the wallet's rpc connection.
        """
        ...

    @typing.overload
    def get_account(self, account_idx: int) -> MoneroAccount:
        """
        Get an account without subaddress information.

        :param int account_idx: specifies the account to get.
        :returns MoneroAccount: the retrieved account.
        :raises MoneroError: if the server does not answer.
        :raises MoneroRpcError: if the server answers with an error.
        """
        ...

    @typing.overload
    def get_account(self, account_idx: int, include_subaddresses: bool) -> MoneroAccount:
        """
        Get an account.

        :param int account_idx: specifies the account to get.
        :param bool include_subaddresses: specifies if subaddresses should be included.
        :returns MoneroAccount: the retrieved account.
        :raises MoneroError: if the server does not answer.
        :raises MoneroRpcError: if the server answers with an error.
        """
        ...

    @typing.overload
    def get_account(self, account_idx: int, include_subaddresses: bool, skip_balances: bool) -> MoneroAccount:
        """
        Get an account, with or without the request of the balances of its subaddresses.

        :param int account_idx: specifies the account to get.
        :param bool include_subaddresses: specifies if subaddresses should be included.
        :param bool skip_balances: specifies if the request of the balances of the subaddresses is skipped, which makes the call faster: their balances are not set.
        :returns MoneroAccount: the retrieved account.
        :raises MoneroError: if the server does not answer.
        :raises MoneroRpcError: if the server answers with an error.
        """
        ...

    @typing.overload
    def get_accounts(self) -> list[MoneroAccount]:
        """
        Get all accounts.

        :returns list[MoneroAccount]: all accounts within the wallet.
        :raises MoneroError: if the server does not answer.
        :raises MoneroRpcError: if the server answers with an error.
        """
        ...

    @typing.overload
    def get_accounts(self, include_subaddresses: bool) -> list[MoneroAccount]:
        """
        Get all accounts.

        :param bool include_subaddresses: specifies if subaddresses should be included.
        :returns list[MoneroAccount]: all accounts within the wallet.
        :raises MoneroError: if the server does not answer.
        :raises MoneroRpcError: if the server answers with an error.
        """
        ...

    @typing.overload
    def get_accounts(self, tag: str) -> list[MoneroAccount]:
        """
        Get accounts with a given tag.

        :param str tag: is the tag for filtering accounts, all accounts if empty.
        :returns list[MoneroAccount]: all accounts for the wallet with the given tag.
        :raises MoneroError: if the server does not answer.
        :raises MoneroRpcError: if the server answers with an error.
        """
        ...

    @typing.overload
    def get_accounts(self, include_subaddresses: bool, tag: str) -> list[MoneroAccount]:
        """
        Get accounts with a given tag.

        :param bool include_subaddresses: specifies if subaddresses should be included.
        :param str tag: is the tag for filtering accounts, all accounts if empty.
        :returns list[MoneroAccount]: all accounts for the wallet with the given tag.
        :raises MoneroError: if the server does not answer.
        :raises MoneroRpcError: if the server answers with an error.
        """
        ...

    @typing.overload
    def get_accounts(self, include_subaddresses: bool, tag: str, skip_balances: bool) -> list[MoneroAccount]:
        """
        Get accounts with a given tag, with or without the request of the balances of their subaddresses.

        :param bool include_subaddresses: specifies if subaddresses should be included.
        :param str tag: is the tag for filtering accounts, all accounts if empty.
        :param bool skip_balances: specifies if the request of the balances of the subaddresses is skipped, which makes the call faster: their balances are not set.
        :returns list[MoneroAccount]: all accounts for the wallet with the given tag.
        :raises MoneroError: if the server does not answer.
        :raises MoneroRpcError: if the server answers with an error.
        """
        ...

    def get_balances(self, account_idx: int | None = None, subaddress_idx: int | None = None) -> MoneroSubaddress:
        """
        Get the balance and the unlocked balance of the wallet, of an account or of a subaddress.

        :param int|None account_idx: is the index of the account, the whole wallet if `None`.
        :param int|None subaddress_idx: is the index of the subaddress within the account, the whole account if `None`. It needs `account_idx`.
        :returns MoneroSubaddress: the balances, in its `balance` and `unlocked_balance`, and nothing else.
        :raises MoneroError: if `subaddress_idx` is given without `account_idx`.
        :raises MoneroError: if the server does not answer.
        :raises MoneroRpcError: if the server answers with an error.
        """
        ...

    @typing.overload
    def get_subaddresses(self, account_idx: int) -> list[MoneroSubaddress]:
        """
        Get all subaddresses in an account.

        :param int account_idx: specifies the account to get subaddresses within.
        :returns list[MoneroSubaddress]: the retrieved subaddresses.
        :raises MoneroError: if the server does not answer.
        :raises MoneroRpcError: if the server answers with an error.
        """
        ...

    @typing.overload
    def get_subaddresses(self, account_idx: int, subaddress_indices: list[int]) -> list[MoneroSubaddress]:
        """
        Get subaddresses in an account.

        :param int account_idx: specifies the account to get subaddresses within.
        :param list[int] subaddress_indices: are specific subaddresses to get (optional).
        :returns list[MoneroSubaddress]: the retrieved subaddresses.
        :raises MoneroError: if the server does not answer.
        :raises MoneroRpcError: if the server answers with an error.
        """
        ...

    @typing.overload
    def get_subaddresses(self, account_idx: int, subaddress_indices: list[int], skip_balances: bool) -> list[MoneroSubaddress]:
        """
        Get subaddresses in an account, with or without the request of their balances.

        :param int account_idx: specifies the account to get subaddresses within.
        :param list[int] subaddress_indices: are specific subaddresses to get, all if empty.
        :param bool skip_balances: specifies if the request of the balances is skipped, which makes the call faster: they are not set.
        :returns list[MoneroSubaddress]: the retrieved subaddresses.
        :raises MoneroError: if the server does not answer.
        :raises MoneroRpcError: if the server answers with an error.
        """
        ...

    @typing.overload
    def open_wallet(self, config: MoneroWalletConfig) -> MoneroWalletRpc:
        """
        Open an existing wallet on the monero-wallet-rpc server.

        :param MoneroWalletConfig config: configures the wallet to open.
        :returns MoneroWalletRpc: this wallet.
        :raises MoneroError: if the server does not answer.
        :raises MoneroRpcError: if the server answers with an error.
        """
        ...

    @typing.overload
    def open_wallet(self, name: str, password: str) -> MoneroWalletRpc:
        """
        Open an existing wallet on the monero-wallet-rpc server.

        :param str name: is the name of the wallet file to open.
        :param str password: is the wallet's password.
        :returns MoneroWalletRpc: this wallet.
        :raises MoneroError: if the server does not answer.
        :raises MoneroRpcError: if the server answers with an error.
        """
        ...

    def stop(self) -> None:
        """
        Save and close the current wallet and stop the RPC server.

        :raises MoneroError: if the server does not answer.
        :raises MoneroRpcError: if the server answers with an error.
        """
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
        :raises MoneroError: if the server does not answer.
        :raises MoneroRpcError: if the server answers with an error.
        """
        ...

    @typing.overload
    def set_daemon_connection(self, connection: MoneroRpcConnection | None, is_trusted: bool | None = None) -> None:
        """
        Set the wallet's daemon connection.

        :param MoneroRpcConnection|None connection: is the connection to set.
        :param bool|None is_trusted: indicates if daemon connection is trusted.
        :raises MoneroError: if the server does not answer.
        :raises MoneroRpcError: if the server answers with an error.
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
        :raises MoneroError: if the server does not answer.
        :raises MoneroRpcError: if the server answers with an error.
        """
        ...
    @typing.overload
    def set_daemon_connection(self, connection: MoneroRpcConnection | None, is_trusted: bool, ssl_options: SslOptions | None) -> None:
        """
        Set daemon connection.

        :param MoneroRpcConnection|None connection: rpc connection to set.
        :param bool is_trusted: set trusted daemon connection.
        :param SslOptions|None ssl_options: rpc connection SSL options.
        :raises MoneroError: if the server does not answer.
        :raises MoneroRpcError: if the server answers with an error.
        """
        ...
