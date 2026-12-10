# Changelog

## Unreleased
- Fixed `key-files` to detect `DSA PRIVATE KEY` and `PGP PRIVATE KEY BLOCK` headers, with synthetic positive fixtures and a CRL negative fixture.
- Fixed docs scope: `agent-setup.md` now notes Codex and Antigravity install the full skill bundle, and `SECURITY.md` reporting scope includes `tools/check.py` and `tools/install_hooks.py`.
- Fixed `scan_repo.py --full` Markdown so snippets containing backticks use a longer code-span fence.
- Added `schema_version: 1` to `scan_repo.py --json` output (additive; all existing keys unchanged).
- Added contributor gate (`tools/check.py`), `unittest` suite (`tests/`), golden snapshots (`tests/golden/`), and CI workflow (`.github/workflows/check.yml`).

## v0.1.0-beta.1
- Initial beta pre-release (`pqc-migration.skill` and `pqc-migration-claude-ai.skill`).
