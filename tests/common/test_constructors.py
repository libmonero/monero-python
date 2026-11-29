import pytest
import logging

from monero import (
    MoneroBan, MoneroDestination, MoneroIntegratedAddress, MoneroKeyImage, MoneroNetworkType, MoneroOutput, MoneroRpcConnection,
    MoneroSubaddress, MoneroTxConfig, MoneroTxPriority, MoneroVersion, MoneroWalletConfig, SslOptions
)

from utils import BaseTestClass

logger: logging.Logger = logging.getLogger("TestConstructors")


@pytest.mark.unit
class TestConstructors(BaseTestClass):
    """Constructors from keywords of the data classes unit tests."""

    # A struct built from keywords equals one whose attributes are set one by one
    def test_key_image(self) -> None:
        expected: MoneroKeyImage = MoneroKeyImage()
        expected.hex = "hex"
        expected.signature = "signature"

        assert MoneroKeyImage(hex="hex", signature="signature") == expected

    def test_version(self) -> None:
        version: MoneroVersion = MoneroVersion(number=65562, is_release=False)

        assert version.number == 65562
        assert version.is_release is False

    def test_ban(self) -> None:
        ban: MoneroBan = MoneroBan(host="192.168.1.1", ip=16885952, is_banned=True, seconds=600)

        assert (ban.host, ban.ip, ban.is_banned, ban.seconds) == ("192.168.1.1", 16885952, True, 600)

    def test_ssl_options(self) -> None:
        options: SslOptions = SslOptions(
            ssl_private_key_path="key", ssl_certificate_path="certificate", ssl_ca_file="ca",
            ssl_allowed_fingerprints=["fingerprint"], ssl_allow_any_cert=True
        )

        assert (options.ssl_private_key_path, options.ssl_certificate_path, options.ssl_ca_file) == ("key", "certificate", "ca")
        assert list(options.ssl_allowed_fingerprints) == ["fingerprint"]
        assert options.ssl_allow_any_cert is True

    def test_output(self) -> None:
        key_image: MoneroKeyImage = MoneroKeyImage(hex="hex")
        output: MoneroOutput = MoneroOutput(
            key_image=key_image, amount=1000, index=2, stealth_public_key="key", mask="mask", ring_output_indices=[1, 2]
        )

        assert output.key_image is key_image
        assert (output.amount, output.index, output.stealth_public_key, output.mask) == (1000, 2, "key", "mask")
        assert list(output.ring_output_indices) == [1, 2]
        assert output.tx is None

    def test_subaddress(self) -> None:
        subaddress: MoneroSubaddress = MoneroSubaddress(
            account_index=1, index=2, address="address", label="label", balance=10, unlocked_balance=5, num_unspent_outputs=3,
            is_used=True, num_blocks_to_unlock=4
        )

        assert (subaddress.account_index, subaddress.index, subaddress.address, subaddress.label) == (1, 2, "address", "label")
        assert (subaddress.balance, subaddress.unlocked_balance, subaddress.num_unspent_outputs) == (10, 5, 3)
        assert (subaddress.is_used, subaddress.num_blocks_to_unlock) == (True, 4)

    def test_integrated_address(self) -> None:
        address: MoneroIntegratedAddress = MoneroIntegratedAddress(
            standard_address="standard", payment_id="payment id", integrated_address="integrated"
        )

        assert (address.standard_address, address.payment_id, address.integrated_address) == ("standard", "payment id", "integrated")

    def test_wallet_config(self) -> None:
        server: MoneroRpcConnection = MoneroRpcConnection("http://localhost:28081")
        config: MoneroWalletConfig = MoneroWalletConfig(
            path="path", password="password", network_type=MoneroNetworkType.TESTNET, server=server, is_trusted_daemon=True,
            seed="seed", seed_offset="offset", primary_address="address", private_view_key="view", private_spend_key="spend",
            restore_height=100, language="English", save_current=False, account_lookahead=2, subaddress_lookahead=3,
            is_multisig=True, regtest=True
        )

        assert config.server is server
        assert (config.path, config.password, config.network_type, config.is_trusted_daemon) == (
            "path", "password", MoneroNetworkType.TESTNET, True)
        assert (config.seed, config.seed_offset, config.primary_address) == ("seed", "offset", "address")
        assert (config.private_view_key, config.private_spend_key) == ("view", "spend")
        assert (config.restore_height, config.language, config.save_current) == (100, "English", False)
        assert (config.account_lookahead, config.subaddress_lookahead, config.is_multisig, config.regtest) == (2, 3, True, True)
        # a copy of a config, also by name, and with the attributes that the keywords replace
        assert MoneroWalletConfig(config) == config
        assert MoneroWalletConfig(config=config) == config
        copy: MoneroWalletConfig = MoneroWalletConfig(config, path="other path")
        assert (copy.path, copy.password, config.path) == ("other path", "password", "path")

    def test_tx_config(self) -> None:
        destination: MoneroDestination = MoneroDestination("address", 1000)
        config: MoneroTxConfig = MoneroTxConfig(
            destinations=[destination], subtract_fee_from=[0], payment_id="payment id", priority=MoneroTxPriority.NORMAL,
            ring_size=16, fee=10, account_index=1, subaddress_indices=[0, 1], can_split=False, relay=True, note="note",
            recipient_name="name", below_amount=5, sweep_each_subaddress=True, key_image="key image"
        )

        assert config.destinations[0] is destination
        assert (list(config.subtract_fee_from), list(config.subaddress_indices)) == ([0], [0, 1])
        assert (config.payment_id, config.priority, config.ring_size, config.fee) == ("payment id", MoneroTxPriority.NORMAL, 16, 10)
        assert (config.account_index, config.can_split, config.relay, config.note) == (1, False, True, "note")
        assert (config.recipient_name, config.below_amount, config.sweep_each_subaddress) == ("name", 5, True)
        assert config.key_image == "key image"
        # a copy of a config, with the attributes that the keywords replace
        assert MoneroTxConfig(config) == config
        copy: MoneroTxConfig = MoneroTxConfig(config, relay=False, subaddress_indices=[2])
        assert (copy.relay, list(copy.subaddress_indices), copy.note) == (False, [2], "note")
        assert (config.relay, list(config.subaddress_indices)) == (True, [0, 1])

    # The address and the amount of a tx config are its attributes, as when they are set one by one
    def test_tx_config_address_and_amount(self) -> None:
        expected: MoneroTxConfig = MoneroTxConfig()
        expected.address = "address"
        expected.amount = 1000

        config: MoneroTxConfig = MoneroTxConfig(address="address", amount=1000)

        assert config == expected
        assert (config.address, config.amount, len(config.destinations)) == ("address", 1000, 0)

    # A keyword that is not given, or is None, leaves the attribute as the empty constructor sets it
    def test_keywords_are_optional(self) -> None:
        assert MoneroKeyImage(hex="hex").signature is None
        assert MoneroSubaddress(label=None) == MoneroSubaddress()
        # these attributes are not optional
        assert MoneroIntegratedAddress(payment_id=None).payment_id == ""
        assert list(SslOptions(ssl_allowed_fingerprints=None).ssl_allowed_fingerprints) == []

    # The constructor takes keywords only
    def test_positional_arguments_raise(self) -> None:
        with pytest.raises(TypeError):
            MoneroKeyImage("hex") # pyright: ignore[reportCallIssue]

    # A list of a struct that is given to another one stays in the first
    def test_lists_are_copied(self) -> None:
        source: MoneroOutput = MoneroOutput(ring_output_indices=[1, 2])
        output: MoneroOutput = MoneroOutput(ring_output_indices=source.ring_output_indices)
        output.ring_output_indices.append(3)

        assert list(source.ring_output_indices) == [1, 2]
        assert list(output.ring_output_indices) == [1, 2, 3]
