################
# Changed by: Crush:gpt-6.1-sol:default
# HUMAN VERIFICATION: lgtm
################

default:
    just --list

# Serve the template files locally.
serve port="8765" directory="template":
    python3 -m http.server {{ quote(port) }} --bind 127.0.0.1 --directory {{ quote(directory) }}

# Render the current template into a new directory.
render directory:
    copier copy --defaults --data name="Test PWA" --data short_name="Test PWA" --data description="Temporary test project." --data copyright_holder="Test" --data copyright_year=2026 . {{ quote(directory) }}

# Open a separate browser session for local checks.
browser browser="webkit" url="http://127.0.0.1:8765":
    playwright-cli --session=pwa-template open {{ quote(url) }} --browser={{ quote(browser) }}

# Generate a temporary project from the template for testing.
test-template:
    #!/usr/bin/env bash
    set -o errexit -o nounset -o pipefail
    output_dir=$(mktemp -d "${TMPDIR:-/tmp}/pwa-tools-template.XXXXXX")
    trap 'rm -rf "$output_dir"' EXIT
    just render "$output_dir"
    printf 'Generated test project at %s\n' "$output_dir"
    find "$output_dir" -maxdepth 2 -type f -print | sort
    just serve 8765 "$output_dir"

# Install dependencies on new machine
install_deps:
    #!/usr/bin/env bash
    set -o errexit -o nounset -o pipefail
    brew install agent-browser playwright-cli
    agent-browser install
    playwright-cli install-browser
