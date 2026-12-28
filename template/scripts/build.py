#!/usr/bin/env -S uv run --script
################
# Changed by: Crush:gpt-6.1-sol:default
# HUMAN VERIFICATION: lgtm
################
# /// script
# requires-python = ">=3.12"
# dependencies = ["cyclopts>=3,<5"]
# ///
"""Chaining build commands."""

import subprocess
from pathlib import Path

from cyclopts import App

app = App()
ROOT = Path(__file__).resolve().parents[1]


def _export_marimo(artifacts_dir: Path) -> None:
    subprocess.run(
        [
            "uv",
            "run",
            str(ROOT / "scripts/marimo_export.py"),
            "--output-dir",
            artifacts_dir,
        ],
        cwd=ROOT,
        check=True,
    )


def _gen_auto_index(artifacts_dir: Path) -> None:
    subprocess.run(
        [
            "uv",
            "run",
            str(ROOT / "scripts/gen_auto_index.py"),
            "--template-path",
            str(ROOT / "templates/auto_index.html.j2"),
            "--output-path",
            str(ROOT / "index.html"),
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


@app.default
def main(*, artifacts_dir: Path = Path()) -> None:
    """Build."""
    artifacts_dir = artifacts_dir.resolve()
    artifacts_dir.mkdir(parents=True, exist_ok=True)
    print("Exporting marimo notebooks.")
    _export_marimo(artifacts_dir=artifacts_dir)
    print("Exported marimo notebooks.")
    print("Generating index.")
    _gen_auto_index(artifacts_dir=artifacts_dir)
    print("Index generated.")


if __name__ == "__main__":
    app()
