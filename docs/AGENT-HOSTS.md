# Agent hosts and portability

Versión en español: [docs/es/AGENT-HOSTS.md](es/AGENT-HOSTS.md).

Career Copilot is local-first. Its canonical portable core is `skills/career-copilot/`: a `SKILL.md`, deterministic Python scripts, references, templates and synthetic examples. It contains no candidate data, credentials or host-profile state.

## Canonical matrix

`contracts/host-capabilities.json` is the versioned, offline source of truth for host classification. It intentionally uses JSON rather than YAML so the repository can validate it with the Python standard library and no new dependency. Read [the host contract](../contracts/host-contract.md) before changing it.

The Phase 1 matrix classifies Hermes Agent, Claude Code, OpenClaw, ChatGPT, Cursor, Codex/ChatGPT Plugins, GitHub Copilot, Google Antigravity, Gemini CLI, Grok CLI, Cline, Roo Code, Muse Code and OpenCode. It records only documented distribution mechanisms and official URLs where this repository has an applicable source. An empty source list is uncertainty, not confirmation.

The classifications mean:

- `executable_verified`: a real adapter passed the contract's clean local lifecycle evidence. Markdown readability is never enough.
- `package_compatible_pending`: a package/format might work, but clean install, discovery, synthetic operation and removal are not proven.
- `native_adapter_required`: an adapter/layout must be built before a host can be tested.
- `guide_only`: instructions may explain the workflow but cannot claim local execution or private-workspace access.
- `not_prioritized`: no compatibility or support commitment.

Hermes Agent is `executable_verified`: `scripts/hermes_lifecycle.py` runs its real local `file://` install, enable/discover, real-loader check of the installed copy (`skills_loaded == 1`, no diagnostics), installed-copy synthetic operation, disable and remove lifecycle in a disposable `HERMES_HOME`, then checks a synthetic external workspace survived. This does not imply catalog admission, a provider configuration, or publication.

Claude Code is `executable_verified`: `scripts/claude_lifecycle.py` builds and hash-checks the local skill-only marketplace, then validates, installs, discovers, runs the installed-core synthetic demo, disables, uninstalls and removes it inside a disposable `CLAUDE_CONFIG_DIR`. The lifecycle verifies an external workspace sentinel and reports one skill with zero hooks/MCP/LSP servers. Read [Claude Code local marketplace package](CLAUDE_CODE.md).

OpenClaw is `executable_verified`: `scripts/openclaw_lifecycle.py` copies the canonical source into its disposable configured managed-skill root, verifies that OpenClaw reports the installed copy as `openclaw-managed`, ready and visible, runs the installed-copy synthetic demo, removes it and verifies that the external synthetic workspace survived. The installed `2026.5.18` CLI does not yet parse the newer `openclaw skills install ./path` form, but it does discover its managed state `skills/` root. No registry, ClawHub, gateway, login, credential, provider, channel, model, network action or publication is involved. Read [OpenClaw local skill evidence](OPENCLAW.md).

## How to update the matrix

1. Do not promote a host for Markdown compatibility alone.
2. Add only official URLs that support the stated distribution fact; leave uncertain facts pending.
3. Keep local requirements and known limits explicit.
4. Before using `executable_verified`, implement a thin adapter and attach reviewable evidence for every [contract criterion](../contracts/host-contract.md#executable-gate-and-evidence), including a real local lifecycle result.
5. Run `python3 scripts/validate_bundle.py` and `python3 -m unittest discover -s tests -v`. The shared synthetic suite validates the contract; it does not pretend uninstalled hosts were tested.

Marketplace text in the matrix is documentation, not a publication, listing, account, submission or admission. Phase 1 adds no host runtime, MCP, hooks, network, telemetry, dependency, permission, account action or external publication.

## Local-host boundary

Any future executable local host must use Python 3.11+ for the core scripts and a private workspace outside the checkout and every Git repository. It must begin in `draft_only` and require current, exact human authorization before an external action. Removing a host package must not remove that external private workspace.

ChatGPT remains guide-only by default: it can prepare reviewable instructions but must not claim it ran a local script, accessed a private workspace, checked a vacancy, updated a tracker, sent a message or submitted an application.
