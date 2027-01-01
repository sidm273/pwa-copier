# Repository instructions

- All reusable commands will be in `justfile`.
- Use `just --list` for common commands.
- For core functional changes edit `template/`, not generated output.
- After HTML or CSS changes, run `just serve`, then `just test-browser`,
  `just test-browser chromium`, and `just test-iphone`.
- Use `just browser` for interactive checks.
- Report test failures and checks not run; do not claim unchecked results.

## Browser tests

- Reuse `scripts/test_browser.py`. Do not create separate test runners.
- Use `just test-browser` or `just test-iphone` with repeatable `--pages`
  arguments.
- Use `just test-sw` and `just test-debug` for PWA checks.
- Pass small page-specific checks using repeatable `--scripts` arguments.
- Each trusted local JS file must evaluate to a function that returns `true` or
  throws a clear error. Async functions are supported.
- Handle browser setup, navigation, waits, and offline transitions in Python.
- Reuse the existing JS execution helper.
- Prefer Playwright locators and assertions for interactions. Use JS for DOM
  checks and browser APIs.

## Development

- Keep local servers running in the background. Do not wait on them in chat.
- Stop a server only when asked. Keep the browser session open unless asked to
  close it.
