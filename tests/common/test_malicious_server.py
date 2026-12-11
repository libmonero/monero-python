from __future__ import annotations

import logging
import os
import subprocess
import sys
import time

import pytest
from monero import MoneroDaemonRpc, MoneroWalletRpc

from utils import BaseTestClass, MaliciousDaemonServer, MaliciousWalletRpcServer, Verdict
from utils.malicious_server import debugger_attached, limit_memory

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


def _allocate_500_mb(uri: str) -> None:
    """Does not call any client: asks for more memory than the limit that the tests give to `run`."""
    bytearray(500 * 1024 * 1024)


def _address_space_limit_is_enforced() -> bool:
    """Whether the system stops a process that asks for more memory than the limit on its address space, as a plain process of Python
    shows it, without the code of the harness. qemu, which runs armhf on the arm runners that can not run 32 bit arm, takes the limit
    and does not apply it: the process allocates what it wants."""
    code: str = "import resource; limit = 300 * 1024 * 1024; resource.setrlimit(resource.RLIMIT_AS, (limit, limit)); bytearray(500 * 1024 * 1024)"
    return subprocess.run([sys.executable, "-c", code], capture_output=True, check=False).returncode != 0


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

    # A call that asks for more memory than its limit fails, instead of taking the memory of the machine
    @pytest.mark.skipif(sys.platform != "linux", reason="the limit on the address space is enforced on Linux")
    @pytest.mark.skipif(debugger_attached(), reason="the limit is not set under a debugger")
    def test_memory_limit_is_enforced(self) -> None:
        if not _address_space_limit_is_enforced():
            pytest.skip("this system does not apply the limit on the address space (qemu does not)")
        with MaliciousDaemonServer() as server:
            result = server.run(_allocate_500_mb, memory_limit_mb=300)
        assert result.verdict is Verdict.OTHER_EXCEPTION, result.detail
        assert result.detail is not None and result.detail.startswith("MemoryError"), result.detail

    # A platform that refuses the limit (macOS may) does not stop the call: it runs without it, bound by the timeout
    @pytest.mark.skipif(sys.platform == "win32", reason="the limit is not set on Windows")
    @pytest.mark.parametrize("error", [ValueError("current limit exceeds maximum limit"), OSError("operation not permitted")])
    def test_refused_memory_limit_is_ignored(self, monkeypatch: pytest.MonkeyPatch, error: Exception) -> None:
        def refuse(which: int, limits: tuple[int, int]) -> None:
            raise error

        monkeypatch.setattr("utils.malicious_server.debugger_attached", lambda: False)
        monkeypatch.setattr("utils.malicious_server.resource.setrlimit", refuse)
        limit_memory(300)
