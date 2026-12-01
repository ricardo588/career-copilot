# Career Copilot 0.17.0 — Cumulative multi-host release

Spanish version: [docs/es/ROADMAP-0.17.0.md](es/ROADMAP-0.17.0.md).

## Release scope

This cumulative release consolidates the portable marketplace package baseline with the multi-host portability work completed after `v0.16.0`.

- Adds the versioned host contract and offline capability matrix for fourteen agent hosts.
- Verifies complete disposable local lifecycles for **Hermes Agent**, **Claude Code**, and **OpenClaw**: install, host discovery, installed-core synthetic operation, and removal while preserving an external synthetic private workspace.
- Keeps one canonical portable core at `skills/career-copilot/`; adapters and builders copy or package that core rather than fork its workflows.
- Fixes portable Hermes skill metadata so the real loader discovers exactly one `career-copilot` skill with zero diagnostics.
- Adds conformance, real-loader, Claude marketplace-builder, and lifecycle verification coverage.

## Confirmed host boundary

| Host | Status | Local distribution path |
|---|---|---|
| Hermes Agent | `executable_verified` | Portable Agent Plugins v1 package through an isolated local `file://` lifecycle. |
| Claude Code | `executable_verified` | Generated, hash-verified, skill-only local marketplace. |
| OpenClaw | `executable_verified` | Canonical source installed into an isolated configured managed-skill root. |

The installed OpenClaw `2026.5.18` CLI does not parse the newer `openclaw skills install ./path` spelling. The verified OpenClaw path is its managed state `skills/` root; it is not a ClawHub publication or admission claim.

All other matrix entries retain their documented pending, adapter-required, guide-only, or not-prioritized classifications. Markdown readability alone is never executable support.

## Safety invariants retained

- The only distributable core is free of candidate data, credentials, profile state, runtime state, telemetry, hooks, MCP servers, services, cron jobs, and install-time network behavior.
- Candidate workspaces remain explicit, private, and outside the checkout, distribution, and Git repositories.
- `draft_only` remains the default; installation, discovery, enabling, and synthetic verification do not authenticate, contact, submit, publish, mutate a real pipeline, or execute a network action.
- Every lifecycle operates in disposable host state and verifies removal preserves the external synthetic workspace.

## Release verification

The local release gates completed against the release candidate:

```bash
python3 scripts/validate_bundle.py
python3 -m unittest discover -s tests -v
python3 skills/career-copilot/scripts/privacy_scan.py
python3 skills/career-copilot/scripts/run_synthetic_demo.py --output-dir <temporary-directory>
python3 scripts/hermes_lifecycle.py
python3 scripts/claude_lifecycle.py
python3 scripts/openclaw_lifecycle.py
hermes plugins doctor . --ci
python3 -m compileall -q scripts contracts tests skills/career-copilot/scripts
git diff --check
```

## Explicit non-claims

`v0.17.0` does **not** publish to ClawHub, submit or admit an Hermes catalog entry, configure a model/provider/channel/gateway, create a user workspace, install a host runtime, or perform any candidate-facing external action. A release tag and GitHub release are repository publication only; each external marketplace or catalog action requires separate authorization and verification.
