from __future__ import annotations

import multiprocessing
import queue
import sys

from dataclasses import dataclass
from enum import Enum
from multiprocessing.context import SpawnContext
from multiprocessing.process import BaseProcess
from typing import Callable, Optional
from typing_extensions import Self, override

from .fake_raw_rpc_server import FakeRawRpcServer

if sys.platform != "win32":
    import resource

# spawn, on every platform: the process that runs a call gets a fresh interpreter of its own, instead of a fork of this one, which
# may already have the bindings loaded, with threads and C++ state of their own (this module's own server runs in a background
# thread, and so does the poller of a client that an earlier test left running)
_CONTEXT: SpawnContext = multiprocessing.get_context("spawn")


class Verdict(Enum):
    """What happened when a call was run against a malicious server, in its own process."""

    OK = "ok"
    """The call returned normally, without raising."""

    RAISED = "raised"
    """The call raised `monero.MoneroError`: the one a client should raise against a server it does not trust."""

    OTHER_EXCEPTION = "other_exception"
    """The call raised an exception that is not `monero.MoneroError`."""

    CRASHED = "crashed"
    """The process ended before it could report an outcome: a signal, a native crash, or a call to `os._exit()`."""

    TIMED_OUT = "timed_out"
    """The call did not end within the time given to `MaliciousRpcServer.run`, and was killed."""


@dataclass
class MaliciousCallResult:
    """What happened when a call was run against a malicious server."""

    verdict: Verdict
    """What happened."""

    detail: Optional[str]
    """The message of the exception, for `RAISED` and `OTHER_EXCEPTION`; the exit code of the process, for `CRASHED`; `None` for
    `OK` and `TIMED_OUT`."""


def debugger_attached() -> bool:
    """Whether this process runs under a debugger: debugpy, which VS Code attaches to the processes that a test starts, or pydevd."""
    return "pydevd" in sys.modules or "debugpy" in sys.modules


def limit_memory(memory_limit_mb: int) -> None:
    """Limits the address space of this process, where the platform takes the limit. One that refuses it (macOS may) leaves the
    process as it is, and the call that it runs is still bound by the timeout of `MaliciousRpcServer.run`. So does a debugger: its
    threads and its modules need more address space than a limit of a few hundred MB leaves, and the process would fail before
    it makes the call.

    :param int memory_limit_mb: limit on the address space of this process, in MB.
    """
    if sys.platform == "win32" or debugger_attached():
        return
    limit: int = memory_limit_mb * 1024 * 1024
    try:
        resource.setrlimit(resource.RLIMIT_AS, (limit, limit))
    except (ValueError, OSError):
        pass


def _run_call(
    call: Callable[[str], None], uri: str, memory_limit_mb: int, outcome: "multiprocessing.Queue[tuple[Verdict, Optional[str]]]"
) -> None:
    """Runs `call(uri)`, with a limit on the memory of this process, and puts its outcome in `outcome`. Run in its own process by
    `MaliciousRpcServer.run`, so that a crash here does not take the rest of the tests down with it.

    :param Callable[[str], None] call: a function at module level, that makes one client of the server and does one call with it.
    :param str uri: uri of the malicious server, given to `call`.
    :param int memory_limit_mb: limit on the address space of this process, in MB; not enforced on Windows, nor where the platform
    refuses it.
    :param multiprocessing.Queue outcome: where the verdict and its detail are put.
    """
    limit_memory(memory_limit_mb)
    # imported here: the parent process, which only starts this one, does not need the bindings
    from monero import MoneroError

    try:
        call(uri)
        outcome.put((Verdict.OK, None))
    except MoneroError as e:
        outcome.put((Verdict.RAISED, str(e)))
    except Exception as e:
        outcome.put((Verdict.OTHER_EXCEPTION, f"{type(e).__name__}: {e}"))


class MaliciousRpcServer(FakeRawRpcServer):
    """A rpc server for tests of how a client reacts to one that is malicious, or just broken: wrong fields, missing ones, extreme
    values, or anything else that `set_response` or `set_json_rpc_response` can send back. `run` makes the call to test in its own
    process, with a limit on its memory and on how long it can take, so that a client which crashes or hangs on a bad response does
    not take the rest of the tests down with it.

    `MoneroDaemonRpc` and `MoneroWalletRpc` need different setup: use `MaliciousDaemonServer` and `MaliciousWalletRpcServer`.

    Use it as a context manager.
    """

    @override
    def __enter__(self) -> Self:
        # FakeRawRpcServer.__enter__ is typed to return a FakeRawRpcServer, which would hide the methods of this class and of its
        # subclasses from a type checker
        super().__enter__()
        return self

    def set_json_rpc_response(self, result: object, status: int = 200) -> None:
        """Set the result that every call to the json rpc endpoint (`/json_rpc`) gets, whatever its method: enough for a test that
        has the client call one method. A call that goes to another path needs `set_response` (inherited) instead.

        :param object result: the `result` of the json rpc response.
        :param int status: http status of the response.
        """
        self.set_response("/json_rpc", {"jsonrpc": "2.0", "id": "0", "result": result}, status)

    def run(self, call: Callable[[str], None], timeout: float = 5.0, memory_limit_mb: int = 300) -> MaliciousCallResult:
        """Run `call(self.uri)` in its own process, and report what happened to it.

        :param Callable[[str], None] call: a function at module level (`multiprocessing` has to pickle it to start the process with
        it, so a lambda, a closure or a local function do not work): makes one client of the server and does one call with it.
        :param float timeout: seconds to wait for the call before killing its process and reporting it as timed out.
        :param int memory_limit_mb: limit on the address space of the process that runs the call, in MB; not enforced on Windows,
        nor where the platform refuses it.
        :returns MaliciousCallResult: what happened.
        """
        outcome: "multiprocessing.Queue[tuple[Verdict, Optional[str]]]" = _CONTEXT.Queue()
        process: BaseProcess = _CONTEXT.Process(target=_run_call, args=(call, self.uri, memory_limit_mb, outcome))
        process.start()
        process.join(timeout)

        if process.is_alive():
            process.terminate()
            process.join(2)
            if process.is_alive():
                process.kill()
                process.join()
            return MaliciousCallResult(Verdict.TIMED_OUT, None)

        try:
            verdict, detail = outcome.get_nowait()
        except queue.Empty:
            # the process ended before it could report an outcome: a signal (a negative exit code, where the platform has one) or
            # a call to os._exit()
            return MaliciousCallResult(Verdict.CRASHED, f"exit code {process.exitcode}")

        return MaliciousCallResult(verdict, detail)


class MaliciousDaemonServer(MaliciousRpcServer):
    """A malicious or broken daemon rpc server: for tests that `MoneroDaemonRpc` raises `monero.MoneroError` against inputs that it
    should not trust, instead of crashing or hanging.

    Use it as a context manager.
    """


class MaliciousWalletRpcServer(MaliciousRpcServer):
    """A malicious or broken wallet rpc server: for tests that `MoneroWalletRpc` raises `monero.MoneroError` against inputs that it
    should not trust, instead of crashing or hanging.

    Use it as a context manager.
    """
