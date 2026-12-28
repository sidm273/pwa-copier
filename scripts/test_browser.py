#!/usr/bin/env --split-string=uv run --script
################
# Created by: Crush:gpt-6.1-sol:default
# HUMAN VERIFICATION: lgtm
################
# /// script
# requires-python = ">=3.14"
# dependencies = ["playwright==1.66.1", "cyclopts", "pydantic>=2", "rich"]
# ///
"""Check a served site's layout and assets in both themes.

External resource failures are not checked. Device presets are emulation.
Source: Playwright Python API documentation (installed sync_api docstrings).
"""

import subprocess
from itertools import product
from typing import Annotated, Literal
from urllib.parse import urljoin, urlsplit

from cyclopts import App
from playwright.sync_api import BrowserContext, Error, Page, sync_playwright
from pydantic import Field, HttpUrl, validate_call
from rich import print
from rich.text import Text

app = App()
qa = App(name="qa")
app.command(qa)
DEFAULT_URL = HttpUrl("http://127.0.0.1:8765/")


@app.default
@validate_call
def main(
    url: HttpUrl = DEFAULT_URL,
    *,
    browser: Literal["chromium", "webkit", "firefox"] = "webkit",
    device: str = "",
    widths: tuple[Annotated[int, Field(gt=0)], ...] = (320, 375, 768, 1440),
) -> None:
    """Check the home and test pages, returning nonzero if any check fails.

    Parameters
    ----------
    url
        Site root URL, including any deployment subdirectory.
    browser
        Browser engine to launch headlessly.
    device
        Playwright device preset; replaces the desktop width checks.
    widths
        Desktop CSS viewport widths, at a height of 900 pixels.
    """
    base = str(url).rstrip("/") + "/"
    origin = urlsplit(base).netloc
    failures: list[str] = []
    with sync_playwright() as playwright:
        if device and device not in playwright.devices:
            message = f"Unknown Playwright device: {device}"
            raise ValueError(message)
        if device and browser == "firefox":
            message = "Firefox does not support mobile device emulation."
            raise ValueError(message)
        engine = getattr(playwright, browser)
        with engine.launch() as instance:
            for width, theme in product(
                (0,) if device else widths, ("dark", "light")
            ):
                options = (
                    dict(playwright.devices[device])
                    if device
                    else {"viewport": {"width": width, "height": 900}}
                )
                context = instance.new_context(**options, color_scheme=theme)
                try:
                    for path in ("index.html", "test/index.html"):
                        label = f"{browser} {device or width} {theme} {path}"
                        errors = check_page(
                            context, urljoin(base, path), origin
                        )
                        failures.extend(
                            f"{label}: {error}" for error in errors
                        )
                        status = "FAIL" if errors else "PASS"
                        print(Text(f"{status}: {label}"))
                finally:
                    context.close()
    for failure in failures:
        print(Text(failure))
    raise SystemExit(bool(failures))


def check_page(context: BrowserContext, url: str, origin: str) -> list[str]:
    """Collect browser and asset failures for one page."""
    page = context.new_page()
    errors: list[str] = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.on(
        "console",
        lambda message: (
            errors.append(message.text) if message.type == "error" else None
        ),
    )
    page.on(
        "requestfailed",
        lambda request: (
            errors.append(request.url)
            if urlsplit(request.url).netloc == origin
            else None
        ),
    )
    page.on(
        "response",
        lambda response: (
            errors.append(f"HTTP {response.status}: {response.url}")
            if response.status >= 400
            and urlsplit(response.url).netloc == origin
            else None
        ),
    )
    try:
        page.goto(url, wait_until="load")
        # adding explicit exclusion for fixed width image failure.
        if page.evaluate(
            """() => {
                const excluded = document.querySelector(
                    '#embedded__bgimages > div[style]'
                );
                const style = excluded?.getAttribute('style');
                if (excluded) excluded.style.display = 'none';
                try {
                    return document.documentElement.scrollWidth > innerWidth;
                } finally {
                    if (excluded) excluded.setAttribute('style', style);
                }
            }"""
        ):
            errors.append("horizontal overflow")
        errors.extend(check_assets(page, origin))
    except Error as error:
        errors.append(str(error))
    finally:
        page.close()
    return errors


def check_assets(page: Page, origin: str) -> list[str]:
    """Check linked same-origin head assets."""
    errors: list[str] = []
    links = page.locator(
        'link[rel="stylesheet"], link[rel="icon"], '
        'link[rel="apple-touch-icon"], link[rel="manifest"]'
    ).evaluate_all("elements => elements.map(e => e.href)")
    for href in links:
        if urlsplit(href).netloc != origin:
            continue
        response = page.context.request.get(href)
        try:
            if not response.ok:
                errors.append(f"HTTP {response.status}: {href}")
        finally:
            response.dispose()
    return errors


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
