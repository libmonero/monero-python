import os
import subprocess
import sys
import textwrap


class ChildProcess:
    """Runs python code in a process of its own: what the tests of a crash guard against ends the process, which would end the tests too."""

    @staticmethod
    def dedent(code: str) -> str:
        """The code without the indentation that it has in the source of a test."""
        return textwrap.dedent(code)

    @staticmethod
    def environment() -> dict[str, str]:
        """The environment of a process that has the same modules as the tests."""
        return {**os.environ, "PYTHONPATH": os.pathsep.join(path for path in sys.path if path)}

    @staticmethod
    def run(code: str, *args: str, timeout: float = 120) -> subprocess.CompletedProcess[str]:
        """Run the code with the same modules as the tests.

        :param str code: python code to run, which gets `args` in `sys.argv[1:]`.
        :param str args: arguments of the code.
        :param float timeout: seconds that the code can take.
        :returns CompletedProcess[str]: the exit code and the output of the process.
        """
        return subprocess.run(
            [sys.executable, "-c", ChildProcess.dedent(code), *args], capture_output=True, text=True, check=False, env=ChildProcess.environment(), timeout=timeout
        )

    @staticmethod
    def ok(code: str, *args: str, timeout: float = 120) -> str:
        """Run the code, which has to end normally.

        :returns str: what the code printed, without the white space around it.
        """
        result: subprocess.CompletedProcess[str] = ChildProcess.run(code, *args, timeout=timeout)
        assert result.returncode == 0, f"the process ended with {result.returncode}: {result.stderr[-400:]}"
        return result.stdout.strip()
