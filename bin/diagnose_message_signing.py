"""Calls the signing and the verification of messages one at a time, and says each before it does it, so that when the process ends in the
middle (the `*** buffer overflow detected ***` of the 32 bit Windows build) the last line says which call it was.

    python bin/diagnose_message_signing.py

It is run by test-unit.yml after the unit tests of 32 bit Windows fail. The wallet is a random one of testnet, the same kind of a
keys-only wallet that the test that ended the process uses.
"""
import faulthandler
import platform
import struct
import sys

faulthandler.enable()


def say(text: str) -> None:
    print(text, flush=True)


say(f"python {platform.python_version()} {struct.calcsize('P') * 8} bit, {platform.platform()}")

from monero import MoneroMessageSignatureType, MoneroNetworkType, MoneroUtils, MoneroWalletConfig, MoneroWalletKeys  # noqa: E402

MESSAGE: str = "This is a super important message which needs to be signed and verified."

say("create a random keys-only wallet")
wallet: MoneroWalletKeys = MoneroWalletKeys.create_wallet_random(MoneroWalletConfig(network_type=MoneroNetworkType.TESTNET))
say("get the primary address")
primary: str = wallet.get_primary_address()
MoneroUtils.validate_address(primary, MoneroNetworkType.TESTNET)

for account_idx, idx in ((0, 0), (0, 1), (1, 0)):
    say(f"get the address {account_idx},{idx}")
    address: str = wallet.get_address(account_idx, idx)
    for kind in (MoneroMessageSignatureType.SIGN_WITH_SPEND_KEY, MoneroMessageSignatureType.SIGN_WITH_VIEW_KEY):
        say(f"sign with {kind.name}, subaddress {account_idx},{idx}")
        signature: str = wallet.sign_message(MESSAGE, kind, account_idx, idx)
        say(f"signed: {len(signature)} characters")
        say(f"verify it, address {account_idx},{idx}")
        result = wallet.verify_message(MESSAGE, address, signature)
        say(f"verified: good={result.is_good}")
        say("verify it with another address")
        result = wallet.verify_message(MESSAGE, wallet.get_address(0, 2), signature)
        say(f"verified: good={result.is_good}")
        say("verify it with an address that is not one")
        result = wallet.verify_message(MESSAGE, "invalid address", signature)
        say(f"verified: good={result.is_good}")

say("all the calls returned")
sys.exit(0)
