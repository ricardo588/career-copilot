# Claude Code local marketplace package

Versión en español: [docs/es/CLAUDE_CODE.md](es/CLAUDE_CODE.md).

## Current evidence

The stdlib-only builder creates a self-contained local marketplace outside this repository. It copies the canonical `skills/career-copilot/` tree, checks every copied file by SHA-256, refuses links and known runtime/private-state names, and emits only:

- `.claude-plugin/marketplace.json` with a relative source below the marketplace root;
- `plugins/career-copilot/.claude-plugin/plugin.json`;
- `plugins/career-copilot/skills/career-copilot/`, an exact checked copy of the canonical core.

The Claude plugin is skill-only. Its manifest declares no hooks, MCP, tools, cron, telemetry, capabilities, configuration schema, credentials, dependencies, or runtime.

Build and inspect a disposable package:

```bash
python3 scripts/build_claude_marketplace.py --output "$(mktemp -d)/career-copilot-claude-marketplace"
```

`python3 -m unittest discover -s tests -v` validates JSON, names, local source shape, capability absence, and complete tree-hash equivalence. The generated output is intentionally untracked and must remain outside the repository.

## Installation and rollback when Claude CLI is available

After reviewing the generated output, use Claude Code's documented commands from the marketplace directory:

```bash
claude plugin validate
claude plugin marketplace add .
claude plugin install career-copilot@career-copilot-local
claude plugin list
# Disable/remove with the documented Claude Code lifecycle commands.
```

Removing the plugin must remove only Claude's installed copy. Keep a user workspace external to the marketplace, checkout, and Git repositories; plugin removal must not delete it.

## Verified local lifecycle

With Claude Code `2.1.326`, the disposable lifecycle now passes:

```bash
python3 scripts/claude_lifecycle.py
```

It builds and validates the local marketplace, adds it into a disposable `CLAUDE_CONFIG_DIR`, installs and discovers `career-copilot@career-copilot-local`, runs the synthetic demo from the **installed** core, disables/uninstalls it, removes the marketplace, and verifies that the external synthetic private workspace survived. `claude plugin details` reports one skill and zero hooks, MCP servers, or LSP servers.

The lifecycle uses no Claude account, login, provider configuration, Anthropic directory submission, or public marketplace. The package is `executable_verified` only for this tested local lifecycle; this does not imply public listing or authorization for publication.

## v0.19 reviewable distribution boundary

`v0.19.0` makes the generated Claude marketplace version follow the canonical portable manifest and records the release-preparation boundary. A distribution artifact may be published only from a validated, immutable upstream tag and must record that exact tag and full commit in its provenance. A public artifact repository or a successful local lifecycle is **not** evidence of Anthropic directory admission, searchability, or installation from an official marketplace.
