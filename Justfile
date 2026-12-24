setup *args:
    uv run --env-file .env --script setup.py {{ args }}

sync *args:
    uv run --env-file .env --script sync.py {{ args }}
