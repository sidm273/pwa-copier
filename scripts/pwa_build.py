#!/usr/bin/env -S uv run --script
################
# Changed by: Crush:gpt-6.1-sol:default
# HUMAN VERIFICATION: lgtm
################
# /// script
# requires-python = ">=3.12"
# dependencies = ["copier>=9,<10", "cyclopts>=3,<5"]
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
        data={
            "name": "PWA Tools Demo",
            "short_name": "PWA Demo",
            "description": "Demo generated from the PWA tools template.",
            "copyright_holder": "PWA tools template contributors",
        },
    )
    _export_marimo(artifacts_dir=artifacts_dir)
    _gen_auto_index(artifacts_dir=artifacts_dir)


def _export_marimo(artifacts_dir: Path) -> None:
    subprocess.run(
        ["uv", "run", "scripts/marimo_export.py", "--output-dir", "."],
        cwd=artifacts_dir,
        check=True,
    )


def _gen_auto_index(artifacts_dir: Path) -> None:
    subprocess.run(
        [
            "uv",
            "run",
            "scripts/gen_auto_index.py",
            "--sections.test",
            "test",
            "--sections.apps",
            "apps",
            "--sections.notebooks",
            "notebooks",
        ],
        cwd=artifacts_dir,
        check=True,
    )


if __name__ == "__main__":
    app()
