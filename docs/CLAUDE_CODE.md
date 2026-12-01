# Claude Code distribution

Versión en español: [docs/es/CLAUDE_CODE.md](es/CLAUDE_CODE.md).

Career Copilot is available to Claude Code through a public, Git-hosted marketplace artifact:

- Marketplace: [`ricardo588/career-copilot-claude-marketplace`](https://github.com/ricardo588/career-copilot-claude-marketplace)
- Current published Agent Skills artifact: [`v1.0.1`](https://github.com/ricardo588/career-copilot-claude-marketplace/releases/tag/v1.0.1)
- Canonical upstream core: Career Copilot [`v0.19.0`](https://github.com/ricardo588/career-copilot/releases/tag/v0.19.0)

The artifact's [`SOURCE.json`](https://github.com/ricardo588/career-copilot-claude-marketplace/blob/main/SOURCE.json) records the immutable upstream tag and full commit. It contains one skill and declares no hooks, MCP servers, LSP servers, tools, services, cron jobs, credentials, provider configuration, telemetry, dependencies or runtime.

## Install from the Git marketplace

With a current Claude Code CLI:

```bash
claude plugin marketplace add ricardo588/career-copilot-claude-marketplace
claude plugin install career-copilot@ricardo-career-copilot --scope user
claude plugin list
claude plugin details career-copilot@ricardo-career-copilot
```

Start a new Claude Code session after installation. Installation does not create a candidate workspace or take an external action; provide a private workspace explicitly before bootstrap/onboarding.

## Disable, uninstall and remove

```bash
claude plugin disable career-copilot@ricardo-career-copilot --scope user
claude plugin uninstall career-copilot@ricardo-career-copilot --scope user
claude plugin marketplace remove ricardo-career-copilot --scope user
```

These commands remove only Claude Code's installed copy and marketplace registration. Keep candidate data outside the artifact, Claude cache/configuration and every Git repository.

## Public Git marketplace is not the Anthropic Directory

This repository is installable as a marketplace controlled by its maintainer. It is **not** evidence of submission, admission, searchability or installation from Anthropic's official Directory. Directory publication is a distinct provider process and requires separate account eligibility and verification.

## Local builder and lifecycle evidence

The stdlib-only builder can produce a self-contained disposable marketplace from the canonical core:

```bash
python3 scripts/build_claude_marketplace.py \
  --output "$(mktemp -d)/career-copilot-claude-marketplace"
```

It copies `skills/career-copilot/`, verifies every copied file by SHA-256, rejects links and known private/runtime paths, and emits only the marketplace manifest, a skill-only plugin manifest, and a checked core copy.

With Claude Code `2.1.326`, the disposable lifecycle passed:

```bash
python3 scripts/claude_lifecycle.py
```

It builds, validates, adds, installs and discovers the marketplace; runs the synthetic demo from the **installed** core; disables, uninstalls and removes it; and verifies that an external synthetic private workspace survived. `claude plugin details` reports exactly one skill and zero hooks, MCP servers or LSP servers.

The lifecycle uses no Claude account, provider configuration, Anthropic Directory submission or network action. It is executable evidence for the documented Git/local marketplace routes, not a claim of Directory admission.
