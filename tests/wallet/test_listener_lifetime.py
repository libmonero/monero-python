from __future__ import annotations

import gc
import weakref

from time import monotonic, sleep

import pytest
from monero import MoneroError, MoneroWalletConfig, MoneroWalletFull, MoneroWalletListener, MoneroWalletRpc

from utils import BaseTestClass, FakeWalletRpcServer, TestUtils as Utils


def _new_wallet() -> MoneroWalletFull:
    """A wallet of its own in memory, with no daemon: the shared one of the tests has the listeners of the others."""
    return MoneroWalletFull.create_wallet(MoneroWalletConfig(path="", password=Utils.WALLET_PASSWORD, network_type=Utils.NETWORK_TYPE))


class _WalletHolder(MoneroWalletListener):
    """Listener that references the wallet that it is added to."""

    def __init__(self, wallet: MoneroWalletFull) -> None:
        super().__init__()
        self.wallet: MoneroWalletFull = wallet


@pytest.mark.unit
class TestMoneroWalletListenerLifetime(BaseTestClass):
    """A listener that Python does not reference any more must stay alive while the wallet has it, as the threads of the wallet call it."""

    #region Tests

    # The wallet keeps its listener alive
    def test_wallet_keeps_its_listener_alive(self) -> None:
        wallet: MoneroWalletFull = Utils.get_wallet_full_offline()
        listener: MoneroWalletListener = MoneroWalletListener()
        listener_ref: weakref.ref[MoneroWalletListener] = weakref.ref(listener)
        wallet.add_listener(listener)
        try:
            del listener
            gc.collect()
            assert listener_ref() is not None, "The wallet does not keep alive its listener"
            assert len(wallet.get_listeners()) == 1
        finally:
            listener_back: MoneroWalletListener | None = listener_ref()
            if listener_back is not None:
                wallet.remove_listener(listener_back)
        assert len(wallet.get_listeners()) == 0

    # The wallet rpc is destroyed while its poller waits for the server
    def test_rpc_wallet_is_destroyed_with_a_request_in_flight(self) -> None:
        # The server of this process answers from a thread of python, which needs the GIL. The destruction of the wallet waits for the
        # request of the poller, and it used to do it with the GIL held: both waited for the other one until the request timed out.
        with FakeWalletRpcServer(response_delay=0.5) as server:
            wallet: MoneroWalletRpc = MoneroWalletRpc(server.uri, timeout_ms=20000)
            wallet.set_poll_period_in_ms(20)
            wallet.add_listener(MoneroWalletListener())
            requests: int = server.num_requests
            deadline: float = monotonic() + 10
            while server.num_requests == requests and monotonic() < deadline:
                sleep(0.005)
            assert server.num_requests > requests, "The poller did not ask the server"

            start: float = monotonic()
            del wallet
            gc.collect()
            elapsed: float = monotonic() - start
            assert elapsed < 10, f"The destruction of the wallet took {elapsed:.1f} s"

    # The wallet lets go of a listener that is removed, and of one that was added many times with one removal
    def test_wallet_releases_a_removed_listener(self) -> None:
        wallet: MoneroWalletFull = _new_wallet()
        listener: MoneroWalletListener = MoneroWalletListener()
        listener_ref: weakref.ref[MoneroWalletListener] = weakref.ref(listener)
        for _ in range(50):
            wallet.add_listener(listener)
        assert len(wallet.get_listeners()) == 1
        wallet.remove_listener(listener)
        del listener
        gc.collect()
        assert listener_ref() is None, "The wallet keeps alive a listener that was removed"

    # Removing a listener that is not the one added, or removing it twice, does not touch the others
    def test_wallet_removes_only_that_listener(self) -> None:
        wallet: MoneroWalletFull = _new_wallet()
        kept: MoneroWalletListener = MoneroWalletListener()
        other: MoneroWalletListener = MoneroWalletListener()
        kept_ref: weakref.ref[MoneroWalletListener] = weakref.ref(kept)
        wallet.add_listener(kept)
        wallet.remove_listener(other)
        wallet.remove_listener(other)
        del kept
        gc.collect()
        assert kept_ref() is not None, "The wallet let go of a listener that was not removed"
        assert len(wallet.get_listeners()) == 1

    # A listener that is in two wallets is kept alive by the one that still has it
    def test_listener_removed_from_one_wallet_is_kept_by_the_other(self) -> None:
        first: MoneroWalletFull = _new_wallet()
        second: MoneroWalletFull = _new_wallet()
        listener: MoneroWalletListener = MoneroWalletListener()
        listener_ref: weakref.ref[MoneroWalletListener] = weakref.ref(listener)
        first.add_listener(listener)
        second.add_listener(listener)
        first.remove_listener(listener)
        del listener
        gc.collect()
        assert listener_ref() is not None, "The second wallet does not keep alive its listener"
        second.remove_listener(listener_ref())  # type: ignore[arg-type]
        gc.collect()
        assert listener_ref() is None

    # A listener that has the wallet, and the wallet that has it, are freed once it is removed
    def test_listener_that_references_its_wallet_is_freed_after_remove(self) -> None:
        wallet: MoneroWalletFull = _new_wallet()
        listener: _WalletHolder = _WalletHolder(wallet)
        wallet_ref: weakref.ref[MoneroWalletFull] = weakref.ref(wallet)
        listener_ref: weakref.ref[_WalletHolder] = weakref.ref(listener)
        wallet.add_listener(listener)
        wallet.remove_listener(listener)
        del wallet, listener
        gc.collect()
        assert listener_ref() is None
        assert wallet_ref() is None, "The wallet is kept alive by its removed listener"

    # A listener that was not added because the wallet is closed is not kept alive
    def test_listener_of_a_closed_wallet_is_not_kept(self) -> None:
        wallet: MoneroWalletFull = _new_wallet()
        wallet.close()
        listener: MoneroWalletListener = MoneroWalletListener()
        listener_ref: weakref.ref[MoneroWalletListener] = weakref.ref(listener)
        with pytest.raises(MoneroError):
            wallet.add_listener(listener)
        del listener
        gc.collect()
        assert listener_ref() is None, "The wallet keeps alive a listener that it refused"

    #endregion
