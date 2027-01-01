#!/usr/bin/env -S uv run --script
################
# Changed by: Crush:gpt-6.1-sol:default
# HUMAN VERIFICATION: lgtm
################
# /// script
# requires-python = ">=3.12"
# dependencies = ["copier>=9,<10", "cyclopts>=3,<5"]
# [tool.uv]
# preview-features = true
# [tool.ty.project-manager]
# script = "uv"
# ///
"""Build a dummy PWA using template."""

import subprocess
from pathlib import Path

from copier import run_copy
from cyclopts import App

app = App()
ROOT = Path(__file__).resolve().parents[1]


@app.default
def build(*, artifacts_dir: Path = Path("_site")) -> None:
    """Build PWA using copier template.

    Copier API: https://copier.readthedocs.io/en/stable/reference/main/#copier.main.run_copy
    """
    if artifacts_dir.exists():
        message = f"Output already exists: {artifacts_dir}"
        raise FileExistsError(message)
    run_copy(
        str(ROOT),
        artifacts_dir,
        defaults=True,
        vcs_ref="HEAD",  # needed for local development.
        data={
            "name": "PWA Tools Demo",
            "short_name": "PWA Demo",
            "description": "Demo generated from the PWA tools template.",
            "copyright_holder": "PWA tools template contributors",
        },
    )
    subprocess.run(
        ["uv", "run", "scripts/build.py"], cwd=artifacts_dir, check=True
    )


if __name__ == "__main__":
    app()
