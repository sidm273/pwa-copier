<!--
################
Created by: Crush:gpt-6.1-sol:default
HUMAN VERIFICATION: lgtm
################
-->
# Repository instructions

- Edit `template/`, not generated output. Keep asset links relative for nested
  pages and GitHub Pages.
- Use `just --list` for common commands. Put reusable commands in `justfile`,
  not here.
- After changes, use `just serve`. Then you can use `just browser` for WebKit or
  `just browser chrome` for Chromium.
- Check the home and test pages in both themes at 320, 375, 768, and 1440 px.
  Report overflow and browser errors; do not claim unchecked results.
