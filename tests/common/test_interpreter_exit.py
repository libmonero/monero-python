from __future__ import annotations

import subprocess
import sys

import pytest
from utils import BaseTestClass, ChildProcess

# A daemon that answers each request for the last block with a new one, in a process of its own: the one that is exiting does not run it
_SERVER: str = """
    import time
    from utils import FakeDaemonRpcServer

    with FakeDaemonRpcServer() as server:
        print(server.uri, flush=True)
        time.sleep(300)
"""

# A daemon with a listener, that the script leaves alive when it ends, while its poller notifies it each millisecond
_CLIENT: str = """
    import sys, time
    from monero import MoneroDaemonListener, MoneroDaemonRpc

    class Listener(MoneroDaemonListener):
        notified: int = 0

        def on_block_header(self, header):
            Listener.notified += 1

    class SlowToFree:
        # The interpreter runs this once it has begun to finalize, for as long as it takes to finish with it: the poller notifies the
        # listener meanwhile, and a thread that takes the GIL at that time is ended by pthread_exit
        def __del__(self):
            end = time.monotonic() + 0.5
            while time.monotonic() < end:
                pass

    daemon = MoneroDaemonRpc(sys.argv[1])
    daemon.set_poll_period_in_ms(1)
    daemon.add_listener(Listener())
    start = time.monotonic()
    while Listener.notified < 3 and time.monotonic() - start < 10:
        time.sleep(0.005)
    _slow = SlowToFree()
    print(Listener.notified, flush=True)
"""


@pytest.mark.unit
class TestInterpreterExit(BaseTestClass):
    """A script that ends with a daemon or a wallet that has a listener must end normally, with the poller still notifying it.

    The poller is a thread of C++: when the interpreter finalizes, a thread that takes the GIL is ended with pthread_exit, which the loop of the
    poller swallowed, and glibc aborted the process ("FATAL: exception not rethrown").
    """

    # Can end a script that leaves a daemon with a listener alive, while its poller notifies the listener
    def test_exit_with_a_listener_that_is_notified(self) -> None:
        server: subprocess.Popen[str] = subprocess.Popen(
            [sys.executable, "-c", ChildProcess.dedent(_SERVER)], stdout=subprocess.PIPE, text=True,
            env=ChildProcess.environment()
        )
        try:
            assert server.stdout is not None
            uri: str = server.stdout.readline().strip()
            assert uri.startswith("http"), "the fake daemon did not start"
            for attempt in range(3):
                result: subprocess.CompletedProcess[str] = ChildProcess.run(_CLIENT, uri)
                assert result.returncode == 0, f"attempt {attempt}: the process ended with {result.returncode}: {result.stderr[-300:]}"
                assert int(result.stdout.strip()) >= 3, "the listener was not notified before the end"
        finally:
            server.kill()
            server.wait(timeout=30)
            if server.stdout is not None:
                server.stdout.close()
