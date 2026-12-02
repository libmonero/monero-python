from __future__ import annotations

import json
import logging

from typing import Optional

import pytest
from monero import MoneroError, MoneroUtils

from utils import BaseTestClass

logger: logging.Logger = logging.getLogger("TestMoneroUtilsBinaryBlocksErrors")

# the miner tx of the genesis block, which is the one block that has no hash to compute: the header of a block is the
# major version, the minor version, the timestamp, the hash of the previous block, and the nonce, then the miner tx and the hashes of the txs
GENESIS_TX: bytes = bytes.fromhex(
    "013c01ff0001ffffffffffff03029b2e4c0281c0b02e7c53291a94d1d0cbff8883f8024f5142ee494ffbbd08807121017767aafcde9be00dcfd098715ebcf7f410dae"
    "bc582fda69d24a28e9d0bc890d1"
)
GENESIS_BLOCK: bytes = bytes.fromhex("010000") + bytes(32) + bytes.fromhex("10270000") + GENESIS_TX + b"\x00"


def _binary_blocks(block: bytes, tx: Optional[bytes] = None, pruned: bool = False) -> bytes:
    """The binary response of a daemon with one block and, if given, one tx of it. The blobs go through a placeholder of their size: the
    conversion from JSON to binary cannot take bytes that are not text."""
    entry: dict[str, object] = {"block": "X" * len(block), "pruned": pruned, "txs": []}
    if tx is not None:
        entry["txs"] = [{"blob": "Y" * len(tx), "prunable_hash": "P" * 32}]
    data: bytes = MoneroUtils.json_to_binary(json.dumps({"status": "OK", "untrusted": False, "blocks": [entry]}))
    data = data.replace(b"X" * len(block), block)
    if tx is not None:
        data = data.replace(b"Y" * len(tx), tx).replace(b"P" * 32, bytes(32))
    return data


@pytest.mark.unit
class TestMoneroUtilsBinaryBlocksErrors(BaseTestClass):
    """Conversion of binary blocks to JSON unit tests, with blobs that the daemon would never send."""

    #region Tests

    # Can convert a block that is valid
    def test_binary_blocks_to_json(self) -> None:
        blocks: dict[str, list[str]] = json.loads(MoneroUtils.binary_blocks_to_json(_binary_blocks(GENESIS_BLOCK)))
        assert len(blocks["blocks"]) == 1
        assert json.loads(blocks["blocks"][0])["major_version"] == 1

    # Can raise an error for a block that is not one
    def test_binary_blocks_to_json_with_a_block_that_is_not_valid(self) -> None:
        with pytest.raises(MoneroError) as exc_info:
            MoneroUtils.binary_blocks_to_json(_binary_blocks(b"not a block blob"))
        assert str(exc_info.value) == "failed to parse block blob at index 0"

    # Can raise an error for a tx that is not one
    def test_binary_blocks_to_json_with_a_tx_that_is_not_valid(self) -> None:
        with pytest.raises(MoneroError) as exc_info:
            MoneroUtils.binary_blocks_to_json(_binary_blocks(GENESIS_BLOCK, b"not a tx blob at all", pruned=True))
        assert str(exc_info.value) == "failed to parse tx blob at index 0"

    #endregion
