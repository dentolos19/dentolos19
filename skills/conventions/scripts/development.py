# /// script
# requires-python = ">=3.13"
# dependencies = []
# ///
"""Runs the second command, with the first one beside it until it ends. Only the second one reads the keyboard."""

import shlex
import signal
import subprocess
import sys

beside, command = (shlex.split(argument) for argument in sys.argv[1:])

with (
    subprocess.Popen(beside, stdin=subprocess.DEVNULL) as helper,
    subprocess.Popen(command) as process,
):
    # Ctrl+C reaches both commands by itself, and they need time to stop.
    signal.signal(signal.SIGINT, lambda *_: None)
    signal.signal(signal.SIGTERM, lambda *_: process.terminate())
    status = process.wait()
    helper.terminate()
sys.exit(status)
