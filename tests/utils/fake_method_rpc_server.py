import json

from time import sleep  # a server that takes its time to answer needs it
from typing import Any, Optional, Sequence, cast
from typing_extensions import override

from .fake_raw_rpc_server import FakeRawRpcHandler, FakeRawRpcServer


class _MethodHandler(FakeRawRpcHandler):
    """Answers a request with the response that the test set for its path, and for its json rpc method if it has one."""

    server: "FakeMethodRpcServer"  # pyright: ignore[reportIncompatibleVariableOverride]

    @override
    def do_POST(self) -> None:
        length: int = int(self.headers.get("Content-Length", "0"))
        request: bytes = self.rfile.read(length)
        self.server.add_request(self.path, request)
        status, data = self.server.get_method_response(self.path, request)
        if self.server.response_delay > 0:
            sleep(self.server.response_delay)
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        # the http client of monero keeps a connection open unless the response says "close" (see FakeRawRpcHandler)
        self.send_header("Connection", "close")
        self.end_headers()
        self.wfile.write(data)


class FakeMethodRpcServer(FakeRawRpcServer):
    """A rpc server for unit tests that answers each json rpc method with the result that the test sets for it, so that a call that makes
    many requests (an account has its balances and its addresses, each one from a method) gets a response for each. A method can have
    a sequence of results, for a server whose answers change from a request to the next. The paths that are not json rpc keep
    the responses of `set_response`.

    Use it as a context manager.
    """

    def __init__(self, response_delay: float = 0.0) -> None:
        """Initialize a new FakeMethodRpcServer.

        :param float response_delay: seconds that the server takes to answer a request, to have requests in flight.
        """
        super().__init__(response_delay)
        self.RequestHandlerClass = _MethodHandler
        self._methods: dict[str, list[tuple[int, bytes]]] = {}
        self._counts: dict[str, int] = {}

    @override
    def __enter__(self) -> "FakeMethodRpcServer":
        # FakeRawRpcServer.__enter__ is typed to return a FakeRawRpcServer, which would hide the methods of this class from a type checker
        super().__enter__()
        return self

    @property
    def methods(self) -> list[str]:
        """The json rpc methods that were requested so far, in order.

        :returns list[str]: the methods.
        """
        found: list[str] = []
        for path, body in self.requests:
            method: Optional[str] = self._method_of(path, body)
            if method is not None:
                found.append(method)
        return found

    def get_params(self, method: str) -> list[Any]:
        """Get the parameters of the requests of a json rpc method.

        :param str method: json rpc method.
        :returns list[Any]: the `params` of each request of the method, in order.
        """
        params: list[Any] = []
        for path, body in self.requests:
            if self._method_of(path, body) == method:
                params.append(json.loads(body).get("params"))
        return params

    def set_method(self, method: str, result: object, status: int = 200) -> None:
        """Set the result of a json rpc method.

        :param str method: json rpc method.
        :param object result: the `result` of the response.
        :param int status: http status of the response.
        """
        self.set_method_sequence(method, [result], status)

    def set_method_sequence(self, method: str, results: Sequence[object], status: int = 200) -> None:
        """Set the results of a json rpc method: the first request gets the first, and so on, and the last one is the result of the
        requests after it.

        :param str method: json rpc method.
        :param list[object] results: the `result` of each response, in order.
        :param int status: http status of the responses.
        """
        replies: list[tuple[int, bytes]] = [(status, json.dumps({"jsonrpc": "2.0", "id": "0", "result": result}).encode()) for result in results]
        with self._lock:
            self._methods[method] = replies
            self._counts[method] = 0

    def set_method_error(self, method: str, code: int, message: str) -> None:
        """Set an error as the response of a json rpc method.

        :param str method: json rpc method.
        :param int code: code of the error.
        :param str message: message of the error.
        """
        data: bytes = json.dumps({"jsonrpc": "2.0", "id": "0", "error": {"code": code, "message": message}}).encode()
        with self._lock:
            self._methods[method] = [(200, data)]
            self._counts[method] = 0

    def get_method_response(self, path: str, request: bytes) -> tuple[int, bytes]:
        """Get the response to a request.

        :param str path: url path of the request.
        :param bytes request: body of the request.
        :returns tuple[int, bytes]: http status and body of the response: the one of the json rpc method that was asked, else the one of the path.
        """
        method: Optional[str] = self._method_of(path, request)
        if method is not None:
            with self._lock:
                replies: Optional[list[tuple[int, bytes]]] = self._methods.get(method)
                if replies:
                    index: int = self._counts[method]
                    self._counts[method] = index + 1
                    return replies[min(index, len(replies) - 1)]
        return self.get_response(path)

    @staticmethod
    def _method_of(path: str, request: bytes) -> Optional[str]:
        """The json rpc method of a request, `None` for one that is not a json rpc one."""
        if path != "/json_rpc":
            return None
        try:
            parsed: Any = json.loads(request)
        except ValueError:
            return None
        if not isinstance(parsed, dict):
            return None
        method: Any = cast("dict[str, Any]", parsed).get("method")
        return method if isinstance(method, str) else None
