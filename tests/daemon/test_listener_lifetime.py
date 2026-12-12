from __future__ import annotations

import gc
import logging
import sys
import weakref

from time import monotonic, sleep
from typing_extensions import override

import pytest
from monero import MoneroBlockHeader, MoneroDaemonListener, MoneroDaemonRpc

from utils import BaseTestClass, FakeDaemonRpcServer

logger: logging.Logger = logging.getLogger("TestMoneroDaemonListenerLifetime")


class _HeaderRecorder(MoneroDaemonListener):
    """Listener that only records the heights it is notified of, in a list that the test keeps."""

    def __init__(self, heights: list[int]) -> None:
        super().__init__()
        self._heights: list[int] = heights
        self.daemon: MoneroDaemonRpc | None = None

    @override
    def on_block_header(self, header: MoneroBlockHeader) -> None:
        assert header.height is not None
        self._heights.append(header.height)


class _FailingListener(MoneroDaemonListener):
    """Listener that fails every time it is notified."""

    @override
    def on_block_header(self, header: MoneroBlockHeader) -> None:
        raise ValueError("the listener failed")


@pytest.mark.unit
class TestMoneroDaemonListenerLifetime(BaseTestClass):
    """A listener that Python does not reference any more must stay alive while the daemon has it.

    The poller of the daemon calls its listeners from a thread of its own. When the listener was freed by Python, the poller called a
    deleted object, and the process died with a segmentation fault.
    """

    #region Tests

    # The poller notifies a listener that nothing but the daemon references
    def test_listener_is_notified_after_python_drops_it(self) -> None:
        heights: list[int] = []
        with FakeDaemonRpcServer() as server:
            daemon: MoneroDaemonRpc = MoneroDaemonRpc(server.uri)
            daemon.set_poll_period_in_ms(20)
            listener: _HeaderRecorder = _HeaderRecorder(heights)
            listener_ref: weakref.ref[_HeaderRecorder] = weakref.ref(listener)
            daemon.add_listener(listener)
            try:
                # the only reference left is the one that add_listener keeps
                del listener
                gc.collect()
                assert listener_ref() is not None, "The daemon does not keep alive its listener"

                # it is called many times, by the thread of the poller, while the objects around it are collected
                deadline: float = monotonic() + 10
                while len(heights) < 10 and monotonic() < deadline:
                    gc.collect()
                    sleep(0.02)
                assert len(heights) >= 10, f"The listener was notified {len(heights)} times"
                assert heights == sorted(heights), f"Block headers out of order: {heights}"
            finally:
                daemon.remove_listeners()

    # The listener is released with the daemon that kept it
    def test_listener_is_released_with_the_daemon(self) -> None:
        heights: list[int] = []
        with FakeDaemonRpcServer() as server:
            daemon: MoneroDaemonRpc = MoneroDaemonRpc(server.uri)
            daemon.set_poll_period_in_ms(20)
            listener: _HeaderRecorder = _HeaderRecorder(heights)
            listener_ref: weakref.ref[_HeaderRecorder] = weakref.ref(listener)
            daemon.add_listener(listener)
            del listener
            gc.collect()
            assert listener_ref() is not None

            # removed once the poller has run: removing a listener right after adding it can make the destruction of the daemon wait forever
            deadline: float = monotonic() + 10
            while len(heights) < 2 and monotonic() < deadline:
                sleep(0.02)
            assert len(heights) >= 2, f"The listener was notified {len(heights)} times"

            daemon.remove_listeners()
            del daemon
            gc.collect()
            assert listener_ref() is None, "The listener is kept alive after its daemon is gone"

    # The daemon lets go of a listener that is removed, once the poller has notified it
    def test_listener_is_released_when_removed(self) -> None:
        heights: list[int] = []
        with FakeDaemonRpcServer() as server:
            daemon: MoneroDaemonRpc = MoneroDaemonRpc(server.uri)
            daemon.set_poll_period_in_ms(20)
            listener: _HeaderRecorder = _HeaderRecorder(heights)
            listener_ref: weakref.ref[_HeaderRecorder] = weakref.ref(listener)
            # the same listener many times is one listener of the daemon
            for _ in range(50):
                daemon.add_listener(listener)
            assert len(daemon.get_listeners()) == 1
            deadline: float = monotonic() + 10
            while len(heights) < 2 and monotonic() < deadline:
                sleep(0.02)
            assert len(heights) >= 2, f"The listener was notified {len(heights)} times"

            daemon.remove_listener(listener)
            del listener
            gc.collect()
            assert listener_ref() is None, "The daemon keeps alive a listener that was removed"
            # and the poller does not call it any more
            notified: int = len(heights)
            sleep(0.2)
            assert len(heights) == notified

    # remove_listeners lets go of all of them, and a daemon that has another listener keeps it
    def test_remove_listeners_releases_all_of_them(self) -> None:
        heights: list[int] = []
        with FakeDaemonRpcServer() as server:
            daemon: MoneroDaemonRpc = MoneroDaemonRpc(server.uri)
            daemon.set_poll_period_in_ms(20)
            first: _HeaderRecorder = _HeaderRecorder(heights)
            second: _HeaderRecorder = _HeaderRecorder(heights)
            first_ref: weakref.ref[_HeaderRecorder] = weakref.ref(first)
            second_ref: weakref.ref[_HeaderRecorder] = weakref.ref(second)
            other: MoneroDaemonRpc = MoneroDaemonRpc(server.uri)
            other.set_poll_period_in_ms(20)
            other.add_listener(second)
            daemon.add_listener(first)
            daemon.add_listener(second)
            deadline: float = monotonic() + 10
            while len(heights) < 4 and monotonic() < deadline:
                sleep(0.02)
            assert len(heights) >= 4, f"The listeners were notified {len(heights)} times"

            daemon.remove_listeners()
            del first, second
            gc.collect()
            assert first_ref() is None, "The daemon keeps alive a listener that remove_listeners removed"
            assert second_ref() is not None, "The other daemon does not keep alive its listener"
            other.remove_listeners()
            gc.collect()
            assert second_ref() is None

    # A listener that has the daemon, and the daemon that has it, are freed once it is removed
    def test_listener_that_references_its_daemon_is_freed_after_remove(self) -> None:
        heights: list[int] = []
        with FakeDaemonRpcServer() as server:
            daemon: MoneroDaemonRpc = MoneroDaemonRpc(server.uri)
            daemon.set_poll_period_in_ms(20)
            listener: _HeaderRecorder = _HeaderRecorder(heights)
            listener.daemon = daemon
            daemon_ref: weakref.ref[MoneroDaemonRpc] = weakref.ref(daemon)
            listener_ref: weakref.ref[_HeaderRecorder] = weakref.ref(listener)
            daemon.add_listener(listener)
            deadline: float = monotonic() + 10
            while len(heights) < 2 and monotonic() < deadline:
                sleep(0.02)
            daemon.remove_listener(listener)
            del daemon, listener
            gc.collect()
            assert listener_ref() is None
            assert daemon_ref() is None, "The daemon is kept alive by its removed listener"

    # Listeners added and removed while the poller notifies: none is called after it is removed, and none is kept
    def test_listeners_added_and_removed_while_the_poller_notifies(self) -> None:
        heights: list[int] = []
        with FakeDaemonRpcServer() as server:
            daemon: MoneroDaemonRpc = MoneroDaemonRpc(server.uri)
            daemon.set_poll_period_in_ms(5)
            kept: _HeaderRecorder = _HeaderRecorder(heights)
            daemon.add_listener(kept)
            deadline: float = monotonic() + 10
            while len(heights) < 3 and monotonic() < deadline:
                sleep(0.01)
            assert len(heights) >= 3, f"The listener was notified {len(heights)} times"

            refs: list[weakref.ref[_HeaderRecorder]] = []
            for i in range(100):
                listener: _HeaderRecorder = _HeaderRecorder([])
                refs.append(weakref.ref(listener))
                daemon.add_listener(listener)
                if i % 3 == 0:
                    sleep(0.002)
                daemon.remove_listener(listener)
                del listener
            gc.collect()
            assert all(ref() is None for ref in refs), "The daemon keeps alive listeners that were removed"
            assert len(daemon.get_listeners()) == 1
            daemon.remove_listeners()

    # The daemon is destroyed while its poller waits for the node
    def test_daemon_is_destroyed_with_a_request_in_flight(self) -> None:
        # The server of this process answers from a thread of python, which needs the GIL. The destruction of the daemon waits for the
        # request of the poller, and it used to do it with the GIL held: both waited for the other one until the request timed out.
        heights: list[int] = []
        with FakeDaemonRpcServer(response_delay=0.5) as server:
            daemon: MoneroDaemonRpc = MoneroDaemonRpc(server.uri, timeout_ms=20000)
            daemon.set_poll_period_in_ms(20)
            daemon.add_listener(_HeaderRecorder(heights))
            requests: int = server.num_requests
            deadline: float = monotonic() + 10
            while server.num_requests == requests and monotonic() < deadline:
                sleep(0.005)
            assert server.num_requests > requests, "The poller did not ask the node"

            start: float = monotonic()
            del daemon
            gc.collect()
            elapsed: float = monotonic() - start
            assert elapsed < 10, f"The destruction of the daemon took {elapsed:.1f} s"

    # The exception of a listener is reported by sys.unraisablehook, and the poller goes on notifying it
    def test_listener_exception_is_reported(self) -> None:
        reported: list[sys.UnraisableHookArgs] = []
        previous = sys.unraisablehook
        sys.unraisablehook = reported.append
        try:
            with FakeDaemonRpcServer() as server:
                daemon: MoneroDaemonRpc = MoneroDaemonRpc(server.uri)
                daemon.set_poll_period_in_ms(20)
                daemon.add_listener(_FailingListener())
                deadline: float = monotonic() + 10
                while len(reported) < 2 and monotonic() < deadline:
                    sleep(0.02)
                daemon.remove_listeners()
        finally:
            sys.unraisablehook = previous
        assert len(reported) >= 2, f"The exception of the listener was reported {len(reported)} times"
        assert reported[0].exc_type is ValueError
        assert str(reported[0].exc_value) == "the listener failed"
        assert reported[0].object == "on_block_header"

    #endregion
