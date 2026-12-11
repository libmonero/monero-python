"""Finds out where the `*** buffer overflow detected ***` of the 32 bit Windows build is, in the first lookup of the DNS.

    python bin/diagnose_dns.py

verify_message() of a wallet takes what is not an address for an OpenAlias name and looks it up in the DNS, which starts the resolver of
monero-project (libunbound) at the first lookup of the process: it reads the servers and the hosts of the system, adds the trust anchors,
and asks for the record of updates.moneropulse.org to know whether the DNSSEC works. The tests of 32 bit Windows end in that call.

The script runs that call in a child process several times, and says how each one ended:

  plain        as the test does it
  log          the same with the log of monero at its lowest level, which says what the resolver does before it ends
  dns_public   with DNS_PUBLIC, which makes the resolver use the server that it says and not read the ones of the system, and skips the probe
  dns_public+log

It is run by test-unit.yml after the unit tests of 32 bit Windows fail. The exit code is always 0: what it reports is in its output.
"""
import os
import platform
import struct
import subprocess
import sys
import tempfile

CHILD = r"""
import os
import sys

from monero import MoneroMessageSignatureType, MoneroNetworkType, MoneroUtils, MoneroWalletConfig, MoneroWalletKeys


def say(text):
    print(text, flush=True)


log = os.environ.get("DIAG_LOG")
if log:
    MoneroUtils.configure_logging(log, True)
    MoneroUtils.set_log_categories("*:TRACE")
    MoneroUtils.set_log_level(4)

wallet = MoneroWalletKeys.create_wallet_random(MoneroWalletConfig(network_type=MoneroNetworkType.TESTNET))
message = "This is a super important message which needs to be signed and verified."
signature = wallet.sign_message(message, MoneroMessageSignatureType.SIGN_WITH_SPEND_KEY, 0, 0)
say("signed, verify it with a name that is not an address")
result = wallet.verify_message(message, os.environ["DIAG_NAME"], signature)
say(f"returned: good={result.is_good}")
"""

# what the child verifies with: no dot, as the test does, and a name that has one
NAMES = ("invalid address", "no-such-name.invalid")


def run(title: str, name: str, env_extra: dict[str, str]) -> None:
    env = {**os.environ, "DIAG_NAME": name, **env_extra}
    print(f"::group::{title}: {name!r}", flush=True)
    result = subprocess.run([sys.executable, "-c", CHILD], env=env, capture_output=True, text=True, timeout=300)
    # the last lines, which are the ones before the end of the process
    for stream in (result.stdout, result.stderr):
        lines = stream.splitlines()
        if len(lines) > 60:
            print(f"... {len(lines) - 60} lines before", flush=True)
        print("\n".join(lines[-60:]), flush=True)
    print(f"::endgroup::\n=> {title}: {name!r} ended with exit code {result.returncode}", flush=True)


def main() -> None:
    print(f"python {platform.python_version()} {struct.calcsize('P') * 8} bit, {platform.platform()}", flush=True)
    with tempfile.TemporaryDirectory() as folder:
        log = os.path.join(folder, "monero.log")
        for name in NAMES:
            run("plain", name, {})
            run("log", name, {"DIAG_LOG": log})
            run("dns_public", name, {"DNS_PUBLIC": "tcp://1.1.1.1"})
            run("dns_public+log", name, {"DNS_PUBLIC": "tcp://1.1.1.1", "DIAG_LOG": log})


if __name__ == "__main__":
    main()
