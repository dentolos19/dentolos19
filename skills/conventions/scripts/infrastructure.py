# /// script
# requires-python = ">=3.13"
# dependencies = []
# ///
"""Deletes every resource of a stage with Alchemy, but only when the stage is named."""

import argparse
import signal
import subprocess
import sys

parser = argparse.ArgumentParser(allow_abbrev=False)
parser.add_argument("command", choices=["destroy"])
parser.add_argument("--stage", required=True)
options, others = parser.parse_known_args()

if not options.stage:
    sys.exit(
        "Name the environment to destroy, such as: just environment=production destroy"
    )

# Ctrl+C reaches Alchemy by itself, which needs time to save what it already deleted.
signal.signal(signal.SIGINT, lambda *_: None)
sys.exit(
    subprocess.run(
        ["bun", "x", "alchemy", "destroy", "--stage", options.stage, *others],
        check=False,
    ).returncode
)
