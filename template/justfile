################
# Changed by: Crush:gpt-6.1-sol:default
# HUMAN VERIFICATION: FIXME TODO lgtm
################
default:
    just --choose

# Build the website.
build:
    uv run scripts/build.py

export-marimo *args:
    uv run scripts/build.py export-marimo {{ args }}

generate-index *args:
    uv run scripts/build.py generate-index {{ args }}

qa command="lint":
    uv run scripts/build.py qa {{ quote(command) }}

# Serve website locally.
serve port="8765":
    python3 -m http.server {{ quote(port) }} --bind 127.0.0.1
