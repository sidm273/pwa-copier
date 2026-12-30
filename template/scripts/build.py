#!/usr/bin/env -S uv run --script
################
# Changed by: Crush:gpt-6.1-sol:default
# HUMAN VERIFICATION: lgtm
# uggggh this seems to be needed.
################
# /// script
# requires-python = ">=3.12"
# dependencies = [
#     "beautifulsoup4", "cyclopts>=3,<5", "jinja2",
#     "pydantic>=2,<3", "pyyaml", "rich",
# ]
# ///
"""Export marimo notebooks and generate the site index."""

import logging
import subprocess
from pathlib import Path
from typing import Literal

import yaml
from bs4 import BeautifulSoup, Tag
from cyclopts import App
from jinja2 import Environment, FileSystemLoader
from pydantic import BaseModel, DirectoryPath, Field, validate_call
from rich.logging import RichHandler

app = App()
qa = App(name="qa")
app.command(qa)
logger = logging.getLogger(__name__)
ROOT = Path(__file__).resolve().parents[1]


class Answers(BaseModel):
    """Validate directory values explicitly loaded from the Copier answers file."""

    mo_apps_dir: str = Field(min_length=1)
    tools_dir: str = Field(min_length=1)


@app.command
@validate_call
def export_marimo(
    *,
    artifacts_dir: Path = Path(),
    source_dir: DirectoryPath,
    mode: Literal["run", "edit"] = "run",
    marimo_version: str = "0.26.1",
) -> None:
    """Export project notebooks to as single file HTML."""
    source_dir = (ROOT / source_dir).resolve()
    source_dir.relative_to(ROOT)
    artifacts_dir = artifacts_dir.resolve()
    for notebook_path in sorted(source_dir.rglob("*.py")):
        if notebook_path.is_file():
            output_path = artifacts_dir / notebook_path.relative_to(
                ROOT
            ).with_suffix(".html")
            output_path.parent.mkdir(parents=True, exist_ok=True)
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
                    str(output_path),
                ],
                cwd=notebook_path.parent,
                check=True,
            )
            logger.info("Exported %s to %s", notebook_path, output_path)


def get_metadata(path: Path, root: Path) -> dict[str, str]:
    """
    Read page metadata and retain a site-relative link.

    Examples
    --------
    >>> from tempfile import TemporaryDirectory
    >>> with TemporaryDirectory() as directory:
    ...     root = Path(directory)
    ...     page = root / "tool.html"
    ...     _ = page.write_text("<title>Tool</title>", encoding="utf-8")
    ...     get_metadata(page, root)
    {'path': 'tool.html', 'title': 'Tool', 'description': ''}
    """
    soup = BeautifulSoup(path.read_text(encoding="utf-8"), "html.parser")
    meta = soup.find("meta", attrs={"name": "description"})
    return {
        "path": path.relative_to(root).as_posix(),
        "title": soup.title.get_text(strip=True) if soup.title else path.stem,
        "description": str(meta.get("content") or "")
        if isinstance(meta, Tag)
        else "",
    }


@app.command
@validate_call
def generate_index(
    *,
    artifacts_dir: Path = Path(),
    sections: dict[str, str],
    template_path: Path = ROOT / "templates/auto_index.html.j2",
) -> None:
    """Index HTML pages in sections relative to the artifacts directory."""
    artifacts_dir = artifacts_dir.resolve()
    pages_by_section = {
        name: [
            get_metadata(path, artifacts_dir)
            for path in sorted((artifacts_dir / directory).rglob("*.html"))
            if path.is_file()
        ]
        for name, directory in sections.items()
    }
    env = Environment(
        loader=FileSystemLoader(template_path.parent), autoescape=True
    )
    template = env.get_template(template_path.name)
    artifacts_dir.mkdir(parents=True, exist_ok=True)
    output_path = artifacts_dir / "index.html"
    output_path.write_text(
        template.render(sections=pages_by_section), encoding="utf-8"
    )
    logger.info("Generated %s", output_path)


@app.default
@validate_call
def build_site(*, artifacts_dir: Path = Path()) -> None:
    """Export configured notebooks and index existing site assets."""
    answers = Answers.model_validate(
        yaml.safe_load(
            (ROOT / ".copier-answers.yml").read_text(encoding="utf-8")
        )
    )
    export_marimo(
        artifacts_dir=artifacts_dir, source_dir=ROOT / answers.mo_apps_dir
    )
    generate_index(
        artifacts_dir=artifacts_dir,
        sections={
            "debug": "debug",
            "marimo_apps": answers.mo_apps_dir,
            "tools": answers.tools_dir,
        },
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
    """Format docstrings."""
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
    """Check cognitive complexity."""
    subprocess.run(
        ["uvx", "complexipy", "--suggest-refactors", __file__], check=True
    )


@qa.command()
def doctest() -> None:
    """Run this script's doctests and exit nonzero on failure."""
    import doctest

    raise SystemExit(bool(doctest.testmod().failed))


if __name__ == "__main__":
    logging.basicConfig(
        level=logging.INFO,
        handlers=[RichHandler(rich_tracebacks=True, show_time=False)],
    )
    app()
