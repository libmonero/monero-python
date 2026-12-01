from __future__ import annotations

import logging
import os
import time

import pytest
from monero import MoneroDaemonRpc, MoneroWalletRpc

from utils import BaseTestClass, MaliciousDaemonServer, MaliciousWalletRpcServer, Verdict

logger: logging.Logger = logging.getLogger("TestMaliciousServer")


def _get_height(uri: str) -> None:
    """A call to test: run by `MaliciousRpcServer.run` in its own process, given the uri of the server."""
    MoneroDaemonRpc(uri).get_height()


def _get_balance(uri: str) -> None:
    """Same, for the wallet rpc client."""
    MoneroWalletRpc(uri).get_balance()


def _exit_without_reporting(uri: str) -> None:
    """Does not call any client: ends the process the way a crash would, before it can report an outcome."""
    os._exit(1)


@pytest.mark.unit
class TestMaliciousServer(BaseTestClass):
    """Unit tests of the MaliciousRpcServer harness itself: whether it correctly tells apart a call that raises MoneroError, one
    that returns normally, one whose process ends without reporting, and one that takes too long. Scenarios with the inputs that a
    real daemon or wallet rpc server can send belong in the tests of those clients, not here."""

    # A well formed response does not make the client raise
    def test_normal_response_does_not_raise(self) -> None:
        with MaliciousDaemonServer() as server:
            server.set_json_rpc_response({"status": "OK", "count": 100})
            result = server.run(_get_height)
        assert result.verdict is Verdict.OK, result.detail

    # An error status is already handled correctly: a baseline for the harness, not a finding
    def test_error_status_raises_moneroerror(self) -> None:
        with MaliciousDaemonServer() as server:
            server.set_json_rpc_response({"status": "Error"})
            result = server.run(_get_height)
        assert result.verdict is Verdict.RAISED, result.detail

    # Invalid JSON is already rejected correctly too
    def test_invalid_json_raises_moneroerror(self) -> None:
        with MaliciousWalletRpcServer() as server:
            server.set_response("/json_rpc", b"not json")
            result = server.run(_get_balance)
        assert result.verdict is Verdict.RAISED, result.detail

    # run() kills the process and reports a timeout, instead of waiting for a slow server
    def test_slow_response_times_out(self) -> None:
        with MaliciousDaemonServer(response_delay=2.0) as server:
            server.set_json_rpc_response({"status": "OK", "count": 100})
            start: float = time.monotonic()
            result = server.run(_get_height, timeout=0.3)
            elapsed: float = time.monotonic() - start
        assert result.verdict is Verdict.TIMED_OUT
        assert elapsed < 2.0, f"run() waited {elapsed:.1f} s instead of killing the process at its own timeout"

    # A process that ends without reporting (a real crash would do the same) is told apart from a timeout or a raised error
    def test_process_that_exits_without_reporting_is_a_crash(self) -> None:
        with MaliciousDaemonServer() as server:
            result = server.run(_exit_without_reporting)
        assert result.verdict is Verdict.CRASHED, result.detail
