default:
    just --choose

# Build the website.
build:
    uv run scripts/build.py

# Serve website locally.
serve port="8765":
    python3 -m http.server {{ quote(port) }} --bind 127.0.0.1
