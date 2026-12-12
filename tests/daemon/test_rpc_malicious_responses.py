from __future__ import annotations

import logging
import sys

import pytest
from monero import MoneroDaemonRpc, MoneroError

from utils import BaseTestClass, FakeRawRpcServer, MaliciousDaemonServer, Verdict
from utils.malicious_server import debugger_attached

logger: logging.Logger = logging.getLogger("TestMoneroDaemonRpcMaliciousResponses")

# the peak of memory that a call may use to read a response of a few MB, in MB
_MAX_PEAK_MB: int = 300


def _nested(depth: int) -> bytes:
    """The response of a daemon whose count is an array nested `depth` levels."""
    return b'{"jsonrpc":"2.0","id":"0","result":{"count":' + b"[" * depth + b"]" * depth + b',"status":"OK"}}'


def _get_height(uri: str) -> None:
    """A call to test, run in its own process by `MaliciousRpcServer.run`."""
    MoneroDaemonRpc(uri).get_height()


def _get_height_in_bounded_memory(uri: str) -> None:
    """Same, and fails if the process used more than `_MAX_PEAK_MB` MB, which the server of the response that it gets would make it use."""
    import resource

    try:
        MoneroDaemonRpc(uri).get_height()
    except MoneroError:
        pass
    peak_mb: float = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024  # in KB on Linux
    assert peak_mb < _MAX_PEAK_MB, f"the call used {peak_mb:.0f} MB to read a response of a few MB"


@pytest.mark.unit
class TestMoneroDaemonRpcMaliciousResponses(BaseTestClass):
    """What a client does with the response of a node that is not to be trusted: it raises a MoneroError, and does not end the process or
    use the memory of the machine. The ones that monero-cpp does not limit yet are known failures: when it does, they pass, and the
    markers are removed."""

    #region Tests

    # Can raise an error for a response of JSON nested to a depth that is not usual
    def test_nested_response_raises(self) -> None:
        with MaliciousDaemonServer() as server:
            server.set_response("/json_rpc", _nested(1000))
            result = server.run(_get_height)
        assert result.verdict is Verdict.RAISED, result.detail

    # Can raise an error for a response of JSON that is nested tens of thousands of levels deep, instead of a stack overflow (CPP-1)
    @pytest.mark.xfail(reason="the parser of JSON of monero-cpp is recursive and has no limit of depth: the process ends with a stack overflow", strict=False)
    def test_deeply_nested_response_raises(self) -> None:
        with MaliciousDaemonServer() as server:
            server.set_response("/json_rpc", _nested(50000))
            result = server.run(_get_height, timeout=30)
        assert result.verdict is Verdict.RAISED, f"{result.verdict.value}: {result.detail}"

    # Can read a response of a few MB without using hundreds of times its size in memory (CPP-2)
    @pytest.mark.skipif(sys.platform != "linux", reason="the peak of memory is read in KB, as Linux gives it")
    @pytest.mark.skipif(debugger_attached(), reason="the limit on the memory of the process is not set under a debugger, and the call would use it all")
    @pytest.mark.xfail(reason="the property tree of monero-cpp takes some hundreds of bytes for each element of an array, and the size of a response has no limit", strict=False)
    def test_large_response_memory(self) -> None:
        body: bytes = b'{"jsonrpc":"2.0","id":"0","result":{"status":"OK","count":1,"junk":[' + b"0," * 2_000_000 + b"0]}}"
        with MaliciousDaemonServer() as server:
            server.set_response("/json_rpc", body)
            # the limit on the memory keeps the call from using the one of the machine: it fails there, instead of at the peak that it needs
            result = server.run(_get_height_in_bounded_memory, timeout=20, memory_limit_mb=1000)
        assert result.verdict is Verdict.OK, f"{result.verdict.value}: {result.detail}"

    # Can refuse to send in clear a request to a uri that has its scheme in uppercase (CPP-3)
    @pytest.mark.xfail(reason="monero-cpp compares the scheme as it is written: HTTPS:// is not taken as TLS, and the request goes in clear", strict=True)
    def test_uppercase_https_does_not_go_in_clear(self) -> None:
        with FakeRawRpcServer() as server:
            server.set_response("/json_rpc", {"jsonrpc": "2.0", "id": "0", "result": {"status": "OK", "count": 1}})
            uri: str = server.uri.replace("http://", "HTTPS://", 1)
            try:
                MoneroDaemonRpc(uri, timeout_ms=3000).get_height()
            except MoneroError:
                pass
            assert server.requests == [], "the request reached a server that does not speak TLS, in clear"

    #endregion
