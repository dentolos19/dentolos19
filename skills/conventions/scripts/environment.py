"""Loads the project's secrets from Infisical, with a local `.env` overriding them outside production."""

import json
import subprocess
import sys
from pathlib import Path

from dotenv import dotenv_values


def load(project: str, environment: str, path: str = "/") -> dict[str, str]:
    remote = read_infisical(project, environment, path)
    if environment == "prod":
        if remote is None:
            sys.exit("Infisical is unavailable, and production never uses `.env`.")
        return remote

    local = {key: value for key, value in dotenv_values(".env").items() if value is not None}
    if remote is None and not Path(".env").exists():
        sys.exit("Infisical is unavailable, and there is no `.env` to use instead.")
    if remote is None:
        print("Infisical is unavailable. Using only `.env`.", file=sys.stderr)
    elif local:
        print(f"`.env` overrides Infisical: {', '.join(sorted(local))}", file=sys.stderr)
    return (remote or {}) | local


def read_infisical(project: str, environment: str, path: str) -> dict[str, str] | None:
    command = ["infisical", "export", "--silent", "--format", "json"]
    command += ["--projectId", project, "--env", environment, "--path", path]
    try:
        # Without an input, a signed-out Infisical fails instead of asking to sign in.
        result = subprocess.run(command, stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=30)
    except (FileNotFoundError, subprocess.TimeoutExpired):
        return None
    if result.returncode != 0:
        return None
    return {secret["key"]: secret["value"] for secret in json.loads(result.stdout)}
