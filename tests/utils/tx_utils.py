import logging

from abc import ABC
from typing import Optional
from monero import MoneroTx, MoneroBlock

from .context import TestContext
from .assert_utils import AssertUtils
from .tx_tester import TxTester

logger: logging.Logger = logging.getLogger("TxUtils")


class TxUtils(ABC):
    """Tx utils for tests."""

    __test__ = False

    @classmethod
    def test_tx_copy(cls, tx: Optional[MoneroTx], context: Optional[TestContext]) -> None:
        """Test monero tx copy.

        :param MoneroTx | None tx: transaction to test copy.
        :param TestContext | None context: test context.
        """
        # copy tx and assert deep equality
        assert tx is not None
        copy: MoneroTx = tx.copy()
        assert isinstance(copy, MoneroTx)
        assert copy.block is None
        if tx.block is not None:
            block_copy: MoneroBlock = tx.block.copy()
            block_copy.txs = [copy]

        AssertUtils.assert_equals(tx, copy)
        assert copy is not tx

        # test different input and output references: the vectors compare by value, so the references of their elements
        assert len(copy.inputs) == len(tx.inputs)
        assert len(copy.outputs) == len(tx.outputs)
        for original, copied in zip([*tx.inputs, *tx.outputs], [*copy.inputs, *copy.outputs]):
            assert copied is not original
            assert copied.amount == original.amount
            assert copied.tx is copy
            if original.key_image is not None:
                assert copied.key_image is not original.key_image

        # test copied tx
        ctx: TestContext = TestContext(context)
        ctx.do_not_test_copy = True # to prevent infinite recursion
        if tx.block is not None:
            block_copy = tx.block.copy()
            block_copy.txs = [copy]
            copy.block = block_copy

        cls.test_tx(copy, ctx)

        # test merging with copy
        merged: MoneroTx = copy
        merged.merge(copy.copy())
        assert str(tx) == str(merged)

    @classmethod
    def test_tx(cls, tx: MoneroTx | None, ctx: TestContext) -> None:
        """Test monero tx.

        :param MoneroTx | None tx: transaction to test.
        :param TestContext ctx: test context.
        """
        assert tx is not None, "No tx provided"
        logger.debug(f"Testing tx: {tx.serialize()}. Context: {ctx.serialize()}")
        tester: TxTester = TxTester(tx, ctx)
        tester.run()

        # test deep copy
        if ctx.do_not_test_copy is not True:
            cls.test_tx_copy(tx, ctx)

    @classmethod
    def test_miner_tx(cls, miner_tx: Optional[MoneroTx], is_binary: bool) -> None:
        """Test monero miner tx.

        :param MoneroTx | None miner_tx: miner transaction to test.
        :param bool is_binary: whether the transaction comes from a binary block request.
        """
        assert miner_tx is not None
        assert miner_tx.is_miner_tx is not None
        assert miner_tx.version is not None
        assert miner_tx.version >= 0
        assert miner_tx.extra is not None
        assert len(miner_tx.extra) > 0
        assert miner_tx.unlock_time is not None
        assert miner_tx.unlock_time >= 0
        assert miner_tx.is_confirmed

        # the number of confirmations is derived from the block depth, which binary blocks don't have
        if is_binary:
            assert miner_tx.num_confirmations is None
        else:
            assert miner_tx.num_confirmations is not None
            assert miner_tx.num_confirmations > 0

        # TODO monero-cpp: can't call cls.test_tx() on miner txs. Neither JSON nor binary requests set their hash,
        # `in_tx_pool`, `is_double_spend_seen` and `fee`, and they are not listed in `block.txs`
