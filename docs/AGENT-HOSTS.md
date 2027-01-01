# Agent hosts and portability

Versión en español: [docs/es/AGENT-HOSTS.md](es/AGENT-HOSTS.md).

Career Copilot is local-first. Its canonical portable core is `skills/career-copilot/`: a `SKILL.md`, deterministic Python scripts, references, templates and synthetic examples. It contains no candidate data, credentials or host-profile state.

## Supported installation paths

Start with the [default installation prompt](INSTALL.md#default-install-with-a-prompt) if your agent can install skills. The prompt is a request, not evidence of support on a new host. For manual setup, the table below links the host-specific alternatives; their commands are not interchangeable.

| Host | Classification | Install path | Guide |
|---|---|---|---|
| Hermes Agent | `executable_verified` | Clone a reviewed release and install an isolated profile from the local checkout. | [Hermes](HERMES.md) |
| Claude Code | `executable_verified` | Add the public Git-hosted marketplace and install its one skill. | [Claude Code](CLAUDE_CODE.md) |
| OpenClaw | `executable_verified` | Copy the canonical core into the existing target agent workspace's `skills/` directory. | [OpenClaw](OPENCLAW.md) |
| Codex | `executable_verified` | Generate a local skill-only marketplace; do not treat it as a public directory listing. | [Codex](CODEX.md) |
| ChatGPT | `guide_only` | Read the workflow only; no local execution or workspace access is claimed. | [Local-host boundary](#local-host-boundary) |

All supported executable paths preserve a user-selected private workspace outside the package/checkouts and Git repositories, begin in `draft_only`, require current exact authorization for each external action, and remove only host-managed files. See the [release index](RELEASES.md) for core versions; separately pinned distributions can lag behind.

## Canonical matrix

`contracts/host-capabilities.json` is the versioned, offline source of truth for host classification. It intentionally uses JSON rather than YAML so the repository can validate it with the Python standard library and no new dependency. Read [the host contract](../contracts/host-contract.md) before changing it.

The Phase 1 matrix classifies Hermes Agent, Claude Code, OpenClaw, Codex, ChatGPT, Cursor, GitHub Copilot, Google Antigravity, Gemini CLI, Grok CLI, Cline, Roo Code, Muse Code and OpenCode. It records only documented distribution mechanisms and official URLs where this repository has an applicable source. An empty source list is uncertainty, not confirmation.

The classifications mean:

- `executable_verified`: a real adapter passed the contract's clean local lifecycle evidence. Markdown readability is never enough.
- `package_compatible_pending`: a package/format might work, but clean install, discovery, synthetic operation and removal are not proven.
- `native_adapter_required`: an adapter/layout must be built before a host can be tested.
- `guide_only`: instructions may explain the workflow but cannot claim local execution or private-workspace access.
- `not_prioritized`: no compatibility or support commitment.

### Evidence summary

- **Hermes Agent:** `scripts/hermes_lifecycle.py` runs a real local `file://` install, enable/discover, real-loader check of the installed copy (`skills_loaded == 1`, no diagnostics), installed-copy synthetic operation, disable and removal in a disposable `HERMES_HOME`, then verifies that an external synthetic workspace survived. This does not imply catalog admission, provider configuration or publication.
- **Claude Code:** `scripts/claude_lifecycle.py` builds and hash-checks the skill-only marketplace, validates, installs, discovers, runs the installed-core synthetic demo, disables, uninstalls and removes it inside a disposable `CLAUDE_CONFIG_DIR`. It verifies an external workspace sentinel and reports one skill with zero hooks/MCP/LSP. This does not imply Anthropic Directory admission.
- **OpenClaw:** `scripts/openclaw_lifecycle.py` copies the canonical source into a disposable configured managed-skill root, verifies that OpenClaw reports the installed copy as `openclaw-managed`, ready and visible, runs the installed-copy synthetic demo, removes the copy and verifies that the external synthetic workspace survived. OpenClaw `2026.5.18` did not parse `openclaw skills install ./path`; the documented workspace/state-directory discovery is the supported route.
- **Codex:** `scripts/build_codex_marketplace.py` generates a hash-verified Apache-2.0 skill-only local marketplace. `scripts/codex_lifecycle.py` passed its complete gated lifecycle from this canonical checkout: prepared restrictive disposable state before personal login, added/discovered the local plugin, invoked the installed skill in a read-only synthetic workspace, removed plugin/marketplace, hash-verified the external workspace and deleted temporary authentication. It does not imply a public OpenAI directory listing.

## License and registry boundary

Career Copilot source and generated artifacts are Apache-2.0. Marketplace/catalog text does not establish publication, listing, account, submission or admission. A provider route that imposes a different license is not supported: ClawHub's current skill-format documentation declares `MIT-0`, so it is not an Apache-2.0 Career Copilot distribution route.

## How to update the matrix

1. Do not promote a host for Markdown compatibility alone.
2. Add only official URLs that support the stated distribution fact; leave uncertain facts pending.
3. Keep local requirements and known limits explicit.
4. Before using `executable_verified`, implement a thin adapter and attach reviewable evidence for every [contract criterion](../contracts/host-contract.md#executable-gate-and-evidence), including a real local lifecycle result.
5. Run `python3 scripts/validate_bundle.py` and `python3 -m unittest discover -s tests -v`. The shared synthetic suite validates the contract; it does not pretend uninstalled hosts were tested.

## Local-host boundary

Any future executable local host must use Python 3.11+ for the core scripts and a private workspace outside the checkout and every Git repository. It must begin in `draft_only` and require current, exact human authorization before an external action. Removing a host package must not remove that external private workspace.

ChatGPT remains guide-only by default: it can prepare reviewable instructions but must not claim it ran a local script, accessed a private workspace, checked a vacancy, updated a tracker, sent a message or submitted an application.
