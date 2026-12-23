setup *args:
    uv run --env-file .env --script setup.py {{ args }}

sync *args:
    #!/usr/bin/env sh
    claude {{ args }} '
    Sync local configurations with this repository using setup.py.
    Pull newer portable preferences into the repo, apply the repo configs to this machine,
    and remove live settings, themes, and skills removed from the repo while keeping machine,
    account, plugin, and runtime state. Redact secrets, summarize changes, and do not commit.
    '
