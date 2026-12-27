# Repository instructions

- All reusable commands will be in `justfile`.
- Use `just --list` for common commands.
- For core functional changes edit `template/`, not generated output.
- After HTML or CSS changes, run `just serve`, then `just test-browser`,
  `just test-browser chromium`, and `just test-iphone`.
- Use `just browser` for interactive checks.
- Report test failures and checks not run; do not claim unchecked results.

## Development

- Keep local servers running in the background. Do not wait on them in chat.
- Stop a server only when asked. Keep the browser session open unless asked to
  close it.
