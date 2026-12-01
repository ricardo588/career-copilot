# Career Copilot 0.19.2 — verified local Codex lifecycle release

Spanish version: [docs/es/ROADMAP-0.19.2.md](es/ROADMAP-0.19.2.md).

`v0.19.2` adds a local, Apache-2.0 Codex distribution route generated from the canonical portable core. It is a local executable-support release, not a public OpenAI plugin-directory listing.

## Included

- `scripts/build_codex_marketplace.py` builds a local skill-only marketplace with a portable plugin manifest, Apache-2.0 license, `SOURCE.json` provenance and a hash-verified copy of `skills/career-copilot/`.
- `scripts/codex_lifecycle.py` performs a gated, two-stage lifecycle: it prepares a disposable `CODEX_HOME` with apps, remote plugins, hooks, subagents and web search disabled; the user completes personal login; then the script installs, discovers, invokes and removes the local plugin.
- The synthetic operation invokes the installed skill with `codex exec --ephemeral --sandbox read-only`, structured JSON output, command-trace inspection and hash verification of an external synthetic workspace.
- The lifecycle rejects preinstalled Codex plugins after login, removes only the local test plugin/marketplace, verifies removal and deletes temporary authentication with the disposable root.
- Tests cover builder equivalence, unsafe output/link refusal, restrictive lifecycle configuration, safe handling of Codex stderr warnings, and read-only `.git` boundary checks.
- Bilingual Codex installation documentation and host capability contract now classify local Codex as `executable_verified`.

## Deliberate non-changes

- No public OpenAI directory submission, marketplace listing, provider admission, account creation, terms acceptance or external publishing route was added.
- No MCP server, hooks, app connector, telemetry, credential, API key, candidate data or private workspace state is distributed.
- The model inference connection to Codex/ChatGPT is required for the synthetic model operation; the lifecycle forbids and verifies no web search, apps/connectors, MCP, other plugin, Git action, Career Copilot external action or workspace write occurs.
- `draft_only`, explicit per-action human authorization and the private-workspace boundary remain unchanged.
- The existing Claude Code marketplace artifact remains independently versioned and is not republished by this release.

## Verification required for publication

- Bundle validation, full unit suite, privacy scan, `compileall` and `git diff --check`.
- A real gated Codex lifecycle in disposable state, including personal login, installed-core read-only synthetic operation, workspace-hash preservation, removal and temporary-auth cleanup.
- Successful branch and tag CI, remote branch/tag readback and published GitHub Release readback.
