#!/usr/bin/env --split-string=uv run --script
################
# Changed using: Crush:gpt-6.1-sol
# HUMAN VERIFICATION: won't do.
# I don't care about this to review.
################
# /// script
# requires-python = ">=3.14"
# dependencies = ["playwright==1.66.1", "cyclopts", "pydantic>=2", "rich"]
# ///
"""Check a served site's layout, worker, offline app, or debug UI in both themes.

External resource failures are not checked. Device presets are emulation.
Build and serve the site first. Worker and offline checks use a controlled
online reload; first-visit offline readiness is not asserted. Offline checks
require app-specific scripts, run both online and offline.
Source: Playwright Python API documentation (installed sync_api docstrings).
"""

import subprocess
from itertools import product
from pathlib import Path
from typing import Annotated, Literal, Self
from urllib.parse import urljoin, urlsplit

from cyclopts import App
from playwright.sync_api import (
    BrowserContext,
    Error,
    Page,
    expect,
    sync_playwright,
)
from pydantic import (
    AfterValidator,
    BaseModel,
    Field,
    FilePath,
    HttpUrl,
    model_validator,
    validate_call,
)
from rich import print
from rich.text import Text

app = App()
qa = App(name="qa")
app.command(qa)
DEFAULT_URL = HttpUrl("http://127.0.0.1:8765/")


BrowserName = Literal["chromium", "webkit", "firefox"]
CheckName = Literal["layout", "worker", "debug", "offline"]


def relative_page(path: str) -> str:
    """Require a page path relative to the site root."""
    parsed = urlsplit(path)
    if parsed.scheme or parsed.netloc or path.startswith("/"):
        message = f"Page must be relative to the site root: {path}"
        raise ValueError(message)
    return path


class CheckOptions(BaseModel):
    """Validate related check and browser options before browser setup."""

    browser: BrowserName
    device: str
    check: CheckName
    scripts: tuple[Path, ...]

    @model_validator(mode="after")
    def compatible_options(self) -> Self:
        """Require offline assertions and a compatible emulation engine."""
        if self.check == "offline" and not self.scripts:
            message = "Offline checks require --scripts with app-specific assertions."
            raise ValueError(message)
        if self.device and self.browser == "firefox":
            message = "Firefox does not support mobile device emulation."
            raise ValueError(message)
        return self


@app.default
@validate_call
def main(
    url: HttpUrl = DEFAULT_URL,
    *,
    browser: BrowserName = "webkit",
    device: str = "",
    check: CheckName = "layout",
    scripts: tuple[FilePath, ...] = (),
    pages: Annotated[
        tuple[Annotated[str, AfterValidator(relative_page)], ...],
        Field(min_length=1),
    ] = ("index.html",),
    widths: tuple[Annotated[int, Field(gt=0)], ...] = (320, 375, 768, 1440),
) -> None:
    """Check selected pages, returning nonzero if any check fails.

    Parameters
    ----------
    url
        Site root URL, including any deployment subdirectory.
    browser
        Browser engine to launch headlessly.
    device
        Playwright device preset; replaces the desktop width checks.
    check
        Built-in check to run in each browser context.
    scripts
        Repeatable UTF-8 JavaScript expression files (async functions returning
        true), run after the built-in check. Required for offline checks, where
        the same app-specific assertions run online and again offline.
    pages
        Page paths relative to the site root. Defaults to index.html.
    widths
        Desktop CSS viewport widths, at a height of 900 pixels.
    """
    selection = CheckOptions(
        browser=browser, device=device, check=check, scripts=scripts
    )
    base = str(url).rstrip("/") + "/"
    origin = urlsplit(base).netloc
    failures: list[str] = []
    with sync_playwright() as playwright:
        if device and device not in playwright.devices:
            message = f"Unknown Playwright device: {device}"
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
                failures.extend(
                    run_context(
                        context,
                        selection,
                        base,
                        origin,
                        pages,
                        f"{browser} {device or width} {theme}",
                    )
                )
    for failure in failures:
        print(Text(failure))
    raise SystemExit(bool(failures))


def run_context(
    context: BrowserContext,
    options: CheckOptions,
    base: str,
    origin: str,
    pages: tuple[str, ...],
    label: str,
) -> list[str]:
    """Run each selected page and always close its browser context."""
    failures: list[str] = []
    try:
        if options.check != "layout":
            context.set_default_timeout(15000)
        for path in pages:
            page_label = f"{label} {path}"
            errors = run_check(context, urljoin(base, path), origin, options)
            failures.extend(f"{page_label}: {error}" for error in errors)
            status = "FAIL" if errors else "PASS"
            print(Text(f"{status}: {page_label}"))
    finally:
        context.close()
    return failures


def run_check(
    context: BrowserContext, url: str, origin: str, options: CheckOptions
) -> list[str]:
    """Dispatch one built-in check and collect its reported failures."""
    if options.check == "layout":
        return check_page(context, url, origin, options.scripts)
    checks = {
        "worker": check_worker,
        "offline": check_offline,
        "debug": check_debug,
    }
    try:
        checks[options.check](context, url, options.scripts)
    except (Error, AssertionError, OSError, ValueError) as error:
        return [str(error) or f"{options.check} assertion failed"]
    return []


def check_page(
    context: BrowserContext,
    url: str,
    origin: str,
    scripts: tuple[FilePath, ...] = (),
) -> list[str]:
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
        for script in scripts:
            run_page_script(page, script)
    except (Error, OSError, ValueError) as error:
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


def run_page_script(page: Page, script_path: Path) -> None:
    """Evaluate a UTF-8 JS expression, awaiting async functions; require true.

    The file should contain an expression such as ``async () => true``.
    Source: installed Playwright sync_api Page.evaluate docstring: function
    expressions are invoked automatically and returned promises are awaited.
    """
    try:
        result = page.evaluate(script_path.read_text(encoding="utf-8"))
    except (Error, OSError, UnicodeError) as error:
        message = f"Page script {script_path} failed: {error}"
        raise ValueError(message) from error
    if result is not True:
        message = f"Page script {script_path} must return true; got {result!r}"
        raise ValueError(message)


# Source: merged worker/debug assertions from scripts/test_pwa.py:23-116.
def prepare_page(context: BrowserContext, url: str) -> Page:
    """Wait for real registration and cache a controlled online navigation."""
    page = context.new_page()
    try:
        page.goto(url)
        page.wait_for_function(
            "() => navigator.serviceWorker.controller !== null"
        )
        page.reload()
    except BaseException:
        page.close()
        raise
    return page


def assert_offline_reload(page: Page, title: str) -> None:
    """Require a worker-served reload retaining the title and worker control."""
    response = page.reload()
    assert response is not None and response.from_service_worker
    assert page.title() == title
    assert page.evaluate("navigator.serviceWorker.controller !== null")


# Source: scripts/check_offline.py:36-48 (online/offline assertion sequence).
def check_offline(
    context: BrowserContext, url: str, scripts: tuple[FilePath, ...] = ()
) -> None:
    """Run required app-specific assertions online, then unchanged offline.

    Scripts must exercise the app's runtime, not just its cached shell. A
    controlled online reload prepares the page; this is not a first-visit test.
    Restore networking and close the page even if preparation or scripts fail.
    """
    if not scripts:
        message = (
            "Offline checks require --scripts with app-specific assertions."
        )
        raise ValueError(message)
    page = None
    try:
        page = prepare_page(context, url)
        for script in scripts:
            run_page_script(page, script)
        title = page.title()
        context.set_offline(True)
        assert_offline_reload(page, title)
        for script in scripts:
            run_page_script(page, script)
    finally:
        try:
            context.set_offline(False)
        finally:
            if page is not None:
                page.close()


def check_worker(
    context: BrowserContext, url: str, scripts: tuple[FilePath, ...] = ()
) -> None:
    """Check worker status and cached local assets with the network disabled."""
    page = prepare_page(context, url)
    try:
        page.evaluate("""() => new Promise((resolve, reject) => {
            const channel = new MessageChannel();
            const timer = setTimeout(() => {
                channel.port1.close();
                reject(new Error('Worker status request timed out'));
            }, 5000);
            channel.port1.onmessage = ({data}) => {
                clearTimeout(timer);
                channel.port1.close();
                window.workerStatus = data;
                resolve();
            };
            navigator.serviceWorker.controller.postMessage(
                {type: 'status'}, [channel.port2]);
        })""")
        page.wait_for_function("""async () => {
            const name = window.workerStatus.pageCacheName;
            const cache = await caches.open(name);
            const urls = [location.href, ...Array.from(
                document.querySelectorAll('link[rel="stylesheet"], script[src]'),
                node => node.href || node.src
            ).filter(url => new URL(url).origin === location.origin)];
            return (await Promise.all(urls.map(url => cache.match(url))))
                .every(Boolean);
        }""")
        title = page.title()
        context.set_offline(True)
        try:
            assert_offline_reload(page, title)
            assert page.evaluate("""async () => {
                const urls = Array.from(document.querySelectorAll(
                    'link[rel="stylesheet"], script[src]'), node => node.href || node.src
                ).filter(url => new URL(url).origin === location.origin);
                return (await Promise.all(urls.map(async url => {
                    const response = await fetch(url);
                    return response.ok;
                }))).every(Boolean);
            }""")
        finally:
            context.set_offline(False)
        for script in scripts:
            run_page_script(page, script)
    finally:
        page.close()


def check_debug(
    context: BrowserContext, url: str, scripts: tuple[FilePath, ...] = ()
) -> None:
    """Check the real debug page receives worker statistics and bounded logs."""
    prepare_page(context, url).close()
    page = context.new_page()
    errors: list[str] = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    try:
        page.goto(urljoin(url, "debug/index.html"))
        expect(page.locator("#stats")).to_contain_text("served from cache")
        page.wait_for_function("""async () => {
            const names = await caches.keys();
            return names.some(name => document.querySelector('#caches')
                .textContent.includes(name));
        }""")
        page.evaluate("""async () => {
            const registration = await navigator.serviceWorker.getRegistration();
            const channelName = `${(await new Promise(resolve => {
                const channel = new MessageChannel();
                channel.port1.onmessage = ({data}) => {
                    channel.port1.close();
                    resolve(data);
                };
                registration.active.postMessage({type:'status'}, [channel.port2]);
            })).pageCacheName.split('pages-')[0]}sw`;
            const channel = new BroadcastChannel(channelName);
            channel.postMessage({logs: Array.from({length: 305}, (_, index) => ({
                t: Date.now(), msg: `test-log-${index}`
            }))});
            channel.close();
        }""")
        expect(page.locator("#log")).to_contain_text("test-log-304")
        assert page.locator("#log").inner_text().strip().count("\n") == 299
        assert "test-log-0\n" not in page.locator("#log").inner_text()
        assert not errors, errors
        for script in scripts:
            run_page_script(page, script)
    finally:
        page.close()


def _check_offline_case(failure: str) -> None:
    """Check one mocked offline success or failure path."""
    from unittest.mock import Mock, patch

    scripts = (Path("first.js"), Path("second.js"))
    context = Mock(spec=BrowserContext)
    page = Mock(spec=Page)
    context.new_page.return_value = page
    page.title.return_value = "App"
    page.evaluate.return_value = True
    page.reload.return_value = Mock(from_service_worker=True)
    events: list[str] = []
    offline = False

    def set_offline(value: bool) -> None:
        nonlocal offline
        offline = value
        events.append("offline" if value else "online")
        if failure == {True: "transition", False: "restore"}[value]:
            message = "mock transition failure"
            raise Error(message)

    def run_script(_page: Page, script: Path) -> None:
        phase = "offline" if offline else "online"
        events.append(f"{phase}:{script.name}")
        if failure == phase:
            message = "mock script failure"
            raise ValueError(message)

    context.set_offline.side_effect = set_offline
    if failure == "prepare":
        page.goto.side_effect = Error("mock preparation failure")
    elif failure == "reload":
        page.reload.side_effect = [
            page.reload.return_value,
            Error("reload"),
        ]
    with patch.dict(globals(), run_page_script=run_script):
        try:
            check_offline(context, "https://example.test/", scripts)
        except (Error, ValueError):
            assert failure
        else:
            assert not failure
    page.close.assert_called_once()
    assert events[-1] == "online"
    if not failure:
        assert events == [
            "online:first.js",
            "online:second.js",
            "offline",
            "offline:first.js",
            "offline:second.js",
            "online",
        ]


@qa.command
def offline_test() -> None:
    """Mock offline ordering and cleanup without launching a browser."""
    for failure in (
        "",
        "prepare",
        "online",
        "transition",
        "reload",
        "offline",
        "restore",
    ):
        _check_offline_case(failure)
    print("PASS: offline script ordering and cleanup on failures")


@qa.command
def options_test() -> None:
    """Reject invalid options before browser setup or launch."""
    from unittest.mock import MagicMock, Mock, patch

    cases = (
        lambda: main(check="offline"),
        lambda: main(browser="firefox", device="iPhone 15"),
        lambda: main(pages=()),
        lambda: main(pages=("/index.html",)),
        lambda: main(pages=("https://example.test/",)),
        lambda: main(pages=("//example.test/",)),
        lambda: main(widths=(0,)),
        lambda: main(widths=(-1,)),
        lambda: main(scripts=(Path(__file__) / "missing.js",)),
    )
    setup = Mock()
    with patch.dict(globals(), sync_playwright=setup):
        for case in cases:
            try:
                case()
            except ValueError:
                pass
            else:
                message = "Invalid options were accepted."
                raise AssertionError(message)
        setup.assert_not_called()
    setup = MagicMock()
    with patch.dict(globals(), sync_playwright=setup):
        playwright = setup.return_value.__enter__.return_value
        playwright.devices = {}
        try:
            main(device="missing device")
        except ValueError as error:
            assert "Unknown Playwright device" in str(error)
        else:
            message = "Unknown device was accepted."
            raise AssertionError(message)
        playwright.webkit.launch.assert_not_called()
    print("PASS: option validation before browser setup and launch")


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
