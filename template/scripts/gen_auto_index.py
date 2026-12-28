#!/usr/bin/env -S uv run --script
################
# Changed by: Crush:gpt-6.1-sol:default
# HUMAN VERIFICATION: FIXME TODO lgtm
################
# /// script
# requires-python = ">=3.12"
# dependencies = ["beautifulsoup4", "jinja2", "cyclopts", "pydantic>=2", "rich"]
# ///
import subprocess
from pathlib import Path

from bs4 import BeautifulSoup
from cyclopts import App
from jinja2 import Environment, FileSystemLoader
from pydantic import validate_call
from rich import print

app = App()
qa = App(name="qa")
app.command(qa)


@app.default
@validate_call
def generate_index(
    *,
    sections: dict[str, str] | None = None,
    template_path: Path = Path("templates/auto_index.html.j2"),
    output_path: Path = Path("auto_index.html"),
) -> None:
    """Generate an HTML index grouped by section name."""
    sections = {"test": "test"} if sections is None else sections
    pages_by_section = {
        name: [
            get_metadata(path)
            for path in sorted(Path(directory).rglob("*.html"))
        ]
        for name, directory in sections.items()
    }
    env = Environment(
        loader=FileSystemLoader(template_path.parent), autoescape=True
    )
    template = env.get_template(template_path.name)
    output_path.write_text(
        template.render(sections=pages_by_section), encoding="utf-8"
    )
    print(f"Generated {output_path}")


def get_metadata(path: Path) -> dict[str, str]:
    soup = BeautifulSoup(path.read_text(encoding="utf-8"), "html.parser")
    meta = soup.find("meta", attrs={"name": "description"})

    return {
        "path": path.as_posix(),
        "title": soup.title.get_text(strip=True) if soup.title else path.stem,
        "description": str(meta.get("content") or "") if meta else "",
    }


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
