from __future__ import annotations

import logging

import pytest
from monero import MoneroNetworkType, MoneroWalletConfig, MoneroWalletKeys

from utils import BaseTestClass

logger: logging.Logger = logging.getLogger("TestMoneroWalletKeysSignatures")


@pytest.mark.unit
class TestMoneroWalletKeysSignatures(BaseTestClass):
    """Keys wallet unit tests of the verification of a message with signatures that cannot be one."""

    #region Tests

    # Can say that a message is not signed when the signature is not one that was made by a wallet
    @pytest.mark.parametrize("signature", [
        "",                  # no header
        "garbage",           # no header
        "SigV2",             # nothing after the header
        "SigV2" + "0OIl",    # letters that are not of base 58
        "SigV2" + "1",       # a number of bytes that a signature does not have
        "SigV1" + "1"
    ])
    def test_verify_message_with_a_signature_that_is_not_valid(self, signature: str) -> None:
        wallet: MoneroWalletKeys = MoneroWalletKeys.create_wallet_random(MoneroWalletConfig(network_type=MoneroNetworkType.MAINNET, language="English"))
        result = wallet.verify_message("message", wallet.get_primary_address(), signature)
        assert result.is_good is False

    #endregion
