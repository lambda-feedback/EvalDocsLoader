# Changelog

## Unreleased

- Documents containing raw HTML (e.g. `<details>` blocks) or link reference
  definitions (`[label]: url`) are fetched instead of failing with `KeyError:
  'HtmlBlock'` / `'LinkReferenceDefinitionBlock'` and being dropped from the site.
  Raw HTML is passed through unchanged; reference definition targets are collected
  like other links.
- In-page anchors (`#section`), protocol-relative URLs and links with any URL scheme
  (`mailto:`, ...) are left unchanged instead of being fetched as supplemental
  files and rewritten to `<function>/#section`.

## 0.3.0

- Switch distribution from PyPI to tagged GitHub Releases. Consumers install with a
  `git`/`git+https` reference pinned to a `vX.Y.Z` tag; the PyPI `evaldocsloader`
  project is deprecated.
- Add `.github/workflows/release.yml`. Run it from **Actions → Release** with a
  `patch`/`minor`/`major`/`pre*` bump: it bumps `pyproject.toml`, commits and tags on
  `main`, builds, and publishes a GitHub Release with the `sdist`/`wheel` attached.
  Also runs on a manually pushed `v*` tag (verified against `pyproject.toml`).
