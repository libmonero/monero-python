import typing

from abc import ABC
from .monero_output_wallet import MoneroOutputWallet
from .monero_block import MoneroBlock
from .monero_transfer import MoneroTransfer
from .monero_tx import MoneroTx
from .monero_tx_wallet import MoneroTxWallet
from .monero_tx_config import MoneroTxConfig
from .monero_network_type import MoneroNetworkType
from .monero_integrated_address import MoneroIntegratedAddress


class MoneroUtils(ABC):
    """Collection of Monero utilities."""

    @staticmethod
    def atomic_units_to_xmr(amount_atomic_units: int) -> float:
        """
        Convert atomic units to XMR.

        :param int amount_atomic_units: amount in atomic units to convert to XMR.
        :returns float: amount in XMR.
        """
        ...

    @staticmethod
    def binary_to_dict(bin: bytes) -> dict[typing.Any, typing.Any]:
        """
        Deserialize a dictionary from binary format.

        :param bytes bin: Dictionary in binary format.
        :returns dict: Deserialized dictionary.
        :raises MoneroError: if the bytes are not valid binary.
        """
        ...

    @staticmethod
    def binary_to_json(bin: bytes) -> str:
        """
        Deserialize a JSON string from binary format.

        :param bytes bin: JSON string in binary format.
        :returns str: The deserialized JSON string.
        :raises MoneroError: if the bytes are not valid binary.
        """
        ...

    @staticmethod
    def binary_blocks_to_json(bin: bytes) -> str:
        """
        Deserialize blocks JSON string from binary format.

        :param bytes bin: blocks JSON string in binary format.
        :returns str: The deserialized blocks in JSON string format.
        :raises MoneroError: if the bytes cannot be parsed.
        """
        ...

    @staticmethod
    def binary_blocks_fast_to_json(bin: bytes) -> str:
        """
        Deserialize blocks JSON string from the daemon's fast (`get_blocks.bin`) binary format.

        :param bytes bin: blocks JSON string in the fast binary format.
        :returns str: The deserialized blocks in JSON string format.
        :raises MoneroError: if the bytes cannot be parsed.
        """
        ...

    @staticmethod
    def configure_logging(path: str, console: bool) -> None:
        """
        Initialize logging.

        :param str path: the path to write logs to.
        :param bool console: specifies whether or not to write to the console.
        """
        ...

    @staticmethod
    def dict_to_binary(dictionary: dict[typing.Any, typing.Any]) -> bytes:
        """
        Converts a dictionary into binary format.

        :param dict dictionary: The dictionary to convert in binary format.
        :returns bytes: Binary format.
        """
        ...

    @staticmethod
    def get_blocks_from_outputs(outputs: typing.Sequence[MoneroOutputWallet]) -> list[MoneroBlock]:
        """
        Get distinct blocks from outputs.

        :param Sequence[MoneroOutputWallet] outputs: Outputs to get blocks from.
        :returns list[MoneroBlock]: Distinct blocks obtained from outputs.
        """
        ...

    @staticmethod
    def get_blocks_from_transfers(transfers: typing.Sequence[MoneroTransfer]) -> list[MoneroBlock]:
        """
        Get distinct blocks from transfers.

        :param Sequence[MoneroTransfer] transfers: Transfers to get blocks from.
        :returns list[MoneroBlock]: Distinct blocks obtained from transfers.
        """
        ...

    @staticmethod
    def get_blocks_from_txs(txs: typing.Sequence[MoneroTxWallet]) -> list[MoneroBlock]:
        """
        Get distinct blocks from transactions.

        :param Sequence[MoneroTxWallet] txs: Transactions to get blocks from.
        :returns list[MoneroBlock]: Distinct blocks obtained from transactions.
        """
        ...

    @staticmethod
    @typing.overload
    def free(block: MoneroBlock) -> None:
        """
        Break the internal parent/child shared_ptr cycles (tx <-> block,
        transfer <-> tx, output <-> tx, ...) that would otherwise keep this
        block's data alive forever, since Python's cyclic garbage collector
        cannot see reference cycles hidden inside C++ shared_ptr members.

        :param MoneroBlock block: block to free.
        """
        ...
    @staticmethod
    @typing.overload
    def free(blocks: typing.Sequence[MoneroBlock]) -> None:
        """
        Free each of the given blocks. See `free(block)`.

        :param Sequence[MoneroBlock] blocks: blocks to free.
        """
        ...
    @staticmethod
    @typing.overload
    def free(tx: MoneroTx) -> None:
        """
        Free the block that owns this transaction (creating one first if the
        transaction is unconfirmed). See `free(block)`.

        :param MoneroTx tx: transaction whose block should be freed.
        """
        ...
    @staticmethod
    @typing.overload
    def free(txs: typing.Sequence[MoneroTxWallet]) -> None:
        """
        Free the distinct blocks referenced by the given transactions. See
        `get_blocks_from_txs` and `free(block)`.

        :param Sequence[MoneroTxWallet] txs: transactions whose blocks should be freed.
        """
        ...
    @staticmethod
    @typing.overload
    def free(transfers: typing.Sequence[MoneroTransfer]) -> None:
        """
        Free the distinct blocks referenced by the given transfers. See
        `get_blocks_from_transfers` and `free(block)`.

        :param Sequence[MoneroTransfer] transfers: transfers whose blocks should be freed.
        """
        ...
    @staticmethod
    @typing.overload
    def free(outputs: typing.Sequence[MoneroOutputWallet]) -> None:
        """
        Free the distinct blocks referenced by the given outputs. See
        `get_blocks_from_outputs` and `free(block)`.

        :param Sequence[MoneroOutputWallet] outputs: outputs whose blocks should be freed.
        """
        ...

    @staticmethod
    def get_integrated_address(network_type: MoneroNetworkType, standard_address: str, payment_id: str = '') -> MoneroIntegratedAddress:
        """
        Get an integrated address.

        :param MoneroNetworkType network_type: is the network type of the integrated address.
        :param str standard_address: is the address to derive the integrated address from.
        :param str payment_id: optionally specifies the integrated address's payment id (defaults to random payment id).
        :returns MoneroIntegratedAddress: the integrated address.
        :raises MoneroError: if the address is not valid.
        """
        ...

    @staticmethod
    def get_payment_uri(config: MoneroTxConfig, network_type: MoneroNetworkType = MoneroNetworkType.MAINNET) -> str:
        """
        Creates a payment URI from a tx configuration.

        :param MoneroTxConfig config: specifies configuration for a payment URI.
        :param MoneroNetworkType network_type: address network type (optional).
        :returns str: the payment URI.
        :raises MoneroError: if the config cannot make a URI, for instance when it has no address.
        """
        ...

    @staticmethod
    def parse_payment_uri(uri: str, network_type: MoneroNetworkType = MoneroNetworkType.MAINNET) -> MoneroTxConfig:
        """
        Parses a payment URI into a tx configuration.

        :param str uri: the payment URI to parse.
        :param MoneroNetworkType network_type: address network type (optional).
        :returns MoneroTxConfig: the parsed tx configuration.
        :raises MoneroError: if the given URI is malformed.
        :raises MoneroError: if the string is not a valid Monero URI.
        """
        ...

    @staticmethod
    def get_ring_size() -> int:
        """
        Get network-enforced ring size.

        :returns int: network-enforced ring size.
        """
        ...

    @staticmethod
    def get_version() -> str:
        """
        Get the version of the monero-python library.

        :returns str: the version of this monero-python library
        """
        ...

    @staticmethod
    def is_valid_address(address: str, network_type: MoneroNetworkType) -> bool:
        """
        Determine if the given address is valid.

        :param str address: is the address to validate.
        :param MoneroNetworkType network_type: is the address's network type.
        :returns bool: `True` if the address is valid, `False` otherwise.
        """
        ...

    @staticmethod
    def is_valid_language(language: str) -> bool:
        """
        Indicates if the given language is valid.

        :param str language: is the language to validate
        :returns bool: `True` if the language is valid, `False` otherwise.
        """
        ...

    @staticmethod
    def is_valid_mnemonic(mnemonic: str, language: str = '') -> bool:
        """
        Indicates if a mnemonic is valid.

        :param str mnemonic: is the mnemonic to validate.
        :param str language: is the mnemonic expected language.
        :returns bool: `True` if the mnemonic is valid, `False` otherwise.
        """
        ...

    @staticmethod
    def is_valid_payment_id(payment_id: str) -> bool:
        """
        Indicates if a payment id is valid.

        :param str payment_id: is the payment id to validate.
        :returns bool: `True` if the payment id is valid, `False` otherwise.
        """
        ...

    @staticmethod
    def is_valid_payment_id_long(payment_id: str) -> bool:
        """
        Indicates if a long (64 hex character) payment id is valid.

        :param str payment_id: is the payment id to validate.
        :returns bool: `True` if the payment id is a valid long payment id, `False` otherwise.
        """
        ...

    @staticmethod
    def is_valid_payment_id_short(payment_id: str) -> bool:
        """
        Indicates if a short (16 hex character) payment id is valid.

        :param str payment_id: is the payment id to validate.
        :returns bool: `True` if the payment id is a valid short payment id, `False` otherwise.
        """
        ...

    @staticmethod
    def is_valid_private_spend_key(private_spend_key: str) -> bool:
        """
        Indicates if a private spend key is valid.

        :param str private_spend_key: is the private spend key to validate.
        :returns bool: `True` if the private spend key is valid, `False` otherwise.
        """
        ...

    @staticmethod
    def is_valid_private_view_key(private_view_key: str) -> bool:
        """
        Indicates if a private view key is valid.

        :param str private_view_key: is the private view key to validate.
        :returns bool: `True` if the private view key is valid, `False` otherwise.
        """
        ...

    @staticmethod
    def is_valid_public_spend_key(public_spend_key: str) -> bool:
        """
        Indicates if a public spend key is valid.

        :param str public_spend_key: is the public spend key to validate.
        :returns bool: `True` if the public spend key is valid, `False` otherwise.
        """
        ...

    @staticmethod
    def is_valid_public_view_key(public_view_key: str) -> bool:
        """
        Indicates if a public view key is valid.

        :param str public_view_key: is the public view key to validate.
        :returns bool: `True` if the public view key is valid, `False` otherwise.
        """
        ...

    @staticmethod
    def json_to_binary(json: str) -> bytes:
        """
        Convert a JSON string into binary format.

        :param str json: JSON string to convert.
        :returns bytes: Binary format.
        :raises MoneroError: if the string is not valid JSON.
        """
        ...

    @staticmethod
    def set_log_level(loglevel: int) -> None:
        """
        Set the library's log level with 0 being least verbose.

        :param int loglevel: the library's log level.
        """
        ...

    @staticmethod
    def set_log_categories(categories: str) -> None:
        """
        Set the library's log categories.

        :param str categories: the library's log categories to set.
        """
        ...

    @staticmethod
    def log_debug(message: str) -> None:
        """
        Log debug message.

        :param str message: the message to log.
        """
        ...

    @staticmethod
    def log_trace(message: str) -> None:
        """
        Log trace message.

        :param str message: the message to log.
        """
        ...

    @staticmethod
    def log_warning(message: str) -> None:
        """
        Log warning message.

        :param str message: the message to log.
        """
        ...

    @staticmethod
    def log_info(message: str) -> None:
        """
        Log info message.

        :param str message: the message to log.
        """
        ...

    @staticmethod
    def log_error(message: str) -> None:
        """
        Log error message.

        :param str message: the message to log.
        """
        ...

    @staticmethod
    def validate_address(address: str, network_type: MoneroNetworkType) -> None:
        """
        Validates the given address.

        :param str address: is the address to validate.
        :param MoneroNetworkType network_type: is the address's network type.
        :raises MoneroError: if the value is not valid.
        """
        ...

    @staticmethod
    def validate_mnemonic(mnemonic: str, language: str = '') -> None:
        """
        Validates the given mnemonic phrase.

        :param str mnemonic: is the mnemonic to validate.
        :param str language: is the mnemonic expected language.
        :raises MoneroError: if the given mnemonic is invalid.
        :raises MoneroError: if the value is not valid.
        """
        ...

    @staticmethod
    def validate_payment_id(payment_id: str) -> None:
        """
        Validate a payment id.

        :param str payment_id: is the payment id to validate.
        :raises MoneroError: if the given payment id is invalid.
        :raises MoneroError: if the value is not valid.
        """
        ...

    @staticmethod
    def validate_payment_id_long(payment_id: str) -> None:
        """
        Validate a long (64 hex character) payment id.

        :param str payment_id: is the payment id to validate.
        :raises MoneroError: if the given payment id is not a valid long payment id.
        :raises MoneroError: if the value is not valid.
        """
        ...

    @staticmethod
    def validate_payment_id_short(payment_id: str) -> None:
        """
        Validate a short (16 hex character) payment id.

        :param str payment_id: is the payment id to validate.
        :raises MoneroError: if the given payment id is not a valid short payment id.
        :raises MoneroError: if the value is not valid.
        """
        ...

    @staticmethod
    def validate_private_spend_key(private_spend_key: str) -> None:
        """
        Validate a private spend key.

        :param str private_spend_key: is the private spend key to validate.
        :raises MoneroError: if the given private spend key is invalid.
        :raises MoneroError: if the value is not valid.
        """
        ...

    @staticmethod
    def validate_private_view_key(private_view_key: str) -> None:
        """
        Validate a private view key.

        :param str private_view_key: is the private view key to validate.
        :raises MoneroError: if the given private view key is invalid.
        :raises MoneroError: if the value is not valid.
        """
        ...

    @staticmethod
    def validate_public_spend_key(public_spend_key: str) -> None:
        """
        Validate a public spend key.

        :param str public_spend_key: is the public spend key to validate.
        :raises MoneroError: if the given public spend key is invalid.
        :raises MoneroError: if the value is not valid.
        """
        ...

    @staticmethod
    def validate_public_view_key(public_view_key: str) -> None:
        """
        Validate a public view key.

        :param str public_view_key: is the public view key to validate.
        :raises MoneroError: if the given public view key is invalid.
        :raises MoneroError: if the value is not valid.
        """
        ...

    @staticmethod
    def xmr_to_atomic_units(amount_xmr: float) -> int:
        """
        Convert XMR to atomic units.

        :param float amount_xmr: amount in XMR to convert to atomic units.
        :returns int: amount in atomic units.
        :raises MoneroError: if the amount is negative or not finite.
        """
        ...
