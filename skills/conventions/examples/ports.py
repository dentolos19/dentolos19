# /// script
# requires-python = ">=3.13"
# dependencies = []
# ///
"""Prints how far to move the given ports so that all of them are free, in steps of 10.

Alchemy reads its stack again on every change, when the running apps already hold their ports. So the recipe chooses
them once, before it starts Alchemy.
"""

import socket
import sys


def is_free(port: int) -> bool:
    try:
        # Tries IPv4 and IPv6, because an app may listen on only one of them.
        socket.create_connection(("localhost", port), timeout=1).close()
    except OSError:
        return True
    return False


ports = [int(port) for port in sys.argv[1:]]
for offset in range(0, 1000, 10):
    if all(is_free(port + offset) for port in ports):
        print(offset)
        break
else:
    sys.exit("No free ports were found.")
