default:
    just --choose

# Serve the generated PWA to the user.
serve port="8765" directory="_site":
    just generate {{ quote(directory) }}
    python3 -m http.server {{ quote(port) }} --bind 127.0.0.1 --directory {{ quote(directory) }}

# Generate template into directory.
generate directory="_site":
    rm --recursive --force {{ quote(directory) }}
    uv run scripts/pwa_build.py --artifacts-dir {{ quote(directory) }}

# Open a separate browser session for local checks.
browser browser="webkit" url="http://127.0.0.1:8765":
    playwright-cli --session=pwa-template open {{ quote(url) }} --browser={{ quote(browser) }}

# Check desktop layouts
test-browser browser="webkit" url="http://127.0.0.1:8765/":
    uv run scripts/test_browser.py {{ quote(url) }} --browser {{ quote(browser) }}

# Check iPhone 15 layouts in WebKit.
test-iphone url="http://127.0.0.1:8765/":
    uv run scripts/test_browser.py {{ quote(url) }} --browser webkit --device "iPhone 15"

# Install dependencies on new machine
install_deps:
    #!/usr/bin/env bash
    set -o errexit -o nounset -o pipefail
    brew install agent-browser playwright-cli
    agent-browser install
    playwright-cli install-browser

# Lint workflow
_zizmor:
    uvx zizmor --gh-token $(gh auth token) .github/workflows/gh_pages.yml
