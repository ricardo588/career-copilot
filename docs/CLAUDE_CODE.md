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

## Boundary and limitation

This machine reports `claude: command not found`. Consequently, Phase 1 completed local structural preparation only: it did not run `claude plugin validate`, add a marketplace, install, discover, disable, or remove a Claude plugin. Claude Code remains `package_compatible_pending` in the matrix. No Claude CLI, package manager, network request, account, login, Anthropic directory submission, or publication was used.
