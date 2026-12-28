#!/usr/bin/env --split-string=uv run --script
################
# Changed by: Crush:gpt-6.1-sol:default
# HUMAN VERIFICATION: lgtm
################
# /// script
# requires-python = ">=3.14"
# dependencies = ["cyclopts==5.3.2", "pydantic==2.14.2", "rich>=15.0.0", "marimo==0.26.0"]
# ///
"""
Export apps in run mode and notebooks in edit mode.

Source: marimo 0.26.0, ``marimo export html-wasm --help``.
"""

import subprocess
from pathlib import Path
from typing import Literal

from cyclopts import App
from pydantic import FilePath, validate_call
from rich import print

app = App()
qa = App(name="qa")
app.command(qa)


@validate_call
def export_html_wasm(
    notebook_path: FilePath,
    output_path: Path,
    mode: Literal["run", "edit"],
    marimo_version: str = "0.26.1",
) -> None:
    """Export one notebook, propagating export errors to the caller."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    # TODO: use pydantic model of marimo cli.
    subprocess.run(
        [
            "uv",
            "run",
            "--with",
            f"marimo=={marimo_version}",
            "marimo",
            "export",
            "html-wasm",
            "--sandbox",
            "--single-file",
            "--force",
            "--mode",
            mode,
            notebook_path.name,
            "--output",
            str(output_path.resolve()),
        ],
        cwd=notebook_path.parent,
        check=True,
    )
    print(f"Exported {notebook_path} to {output_path}")


@app.default
@validate_call
def export(
    output_dir: Path = Path("_site"),
) -> None:
    """Recursively export apps and notebooks, preserving their paths."""
    for directory, mode in (("apps", "run"), ("notebooks", "edit")):
        for notebook_path in sorted(Path(directory).rglob("*.py")):
            if notebook_path.is_file():
                export_html_wasm(
                    notebook_path=notebook_path,
                    output_path=output_dir
                    / notebook_path.with_suffix(".html"),
                    mode=mode,
                )


@qa.command
def lint() -> None:
    """Check formatting, lint rules, and types for this script."""
    subprocess.run(["uvx", "ruff", "format", "--check", __file__], check=True)
    subprocess.run(["uvx", "ruff", "check", __file__], check=True)
    typecheck()


@qa.command
def format() -> None:
    """Format this script with Ruff."""
    subprocess.run(["uvx", "ruff", "format", __file__], check=True)


@qa.command
def docstr_format() -> None:
    """Format docstrings script with ``format-docstring``."""
    result = subprocess.run(
        ["uvx", "format-docstring", "--docstring-style", "numpy", __file__],
        check=False,
    )
    if result.returncode not in (0, 1):
        result.check_returncode()


@qa.command
def typecheck() -> None:
    """Check this script's types using its inline dependencies."""
    subprocess.run(
        [
            "uvx",
            "ty",
            "check",
            "--config",
            'project-manager.script="uv"',
            __file__,
        ],
        check=True,
    )


@qa.command
def complexity_lint() -> None:
    """Check this script's cognitive complexity and suggest refactors."""
    subprocess.run(
        ["uvx", "complexipy", "--suggest-refactors", __file__], check=True
    )


@qa.command()
def doctest() -> None:
    """Run this script's doctests and exit nonzero on failure."""
    import doctest

    raise SystemExit(bool(doctest.testmod().failed))


if __name__ == "__main__":
    app()
