# Career Copilot 0.19.0 — Claude Code marketplace-directory preparation release

Spanish version: [docs/es/ROADMAP-0.19.0.md](es/ROADMAP-0.19.0.md).

## Release scope

`v0.19.0` prepares a reproducible Claude Code distribution from the single canonical core at `skills/career-copilot/`.

- The Claude marketplace builder reads the version from the canonical portable manifest, preventing the generated plugin from silently carrying an obsolete release number.
- The builder continues to copy and SHA-256 verify the canonical core, while rejecting links and private/runtime-state paths.
- The documented package remains skill-only: no hooks, MCP server, tools, telemetry, credentials, configuration schema, dependencies, service, cron or install-time networking is introduced.
- Provenance for any external distribution artifact must identify the validated upstream tag and exact full commit; generated artifacts are not a second implementation authority.

## Evidence boundary

The Claude Code disposable lifecycle remains locally verified: validate, add marketplace, install, discover, run the installed-core synthetic operation, disable, uninstall, remove, and preserve an external synthetic private workspace.

This evidence proves only the tested local lifecycle. It does **not** establish Anthropic directory submission, admission, searchability, review, official listing, hosted installation, or any provider endorsement.

## Safety invariants retained

- Candidate workspaces remain explicit, private and outside the checkout, marketplace artifact and Git repositories.
- `draft_only` remains the default; no distribution step contacts, applies, publishes, authenticates or mutates a real candidate pipeline.
- Publication to any external directory is a separate, authorized action and must be read back before it is claimed.

## Release verification

```bash
python3 scripts/validate_bundle.py
python3 -m unittest discover -s tests -v
python3 skills/career-copilot/scripts/privacy_scan.py .
python3 scripts/claude_lifecycle.py
python3 -m compileall -q scripts contracts tests skills/career-copilot/scripts
git diff --check
```
