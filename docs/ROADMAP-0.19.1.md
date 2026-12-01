# Career Copilot 0.19.1 — immutable multi-host documentation release

Spanish version: [docs/es/ROADMAP-0.19.1.md](es/ROADMAP-0.19.1.md).

`v0.19.1` turns the verified multi-host installation guidance already published on `main` into an immutable, versioned release. It is a documentation and distribution-provenance release: the portable skill's operational behavior, privacy boundary and external-action policy are unchanged.

## Included

- Bilingual README and installation overview centered on the canonical portable core rather than Hermes alone.
- Concrete, host-specific installation/update/removal routes for Hermes Agent, Claude Code and OpenClaw.
- A dedicated Hermes installation guide, with the prior profile-install instructions retained under `docs/HERMES.md` and its Spanish counterpart.
- Claude Code documentation pointing to the Git-hosted marketplace artifact and distinguishing it from Anthropic Directory admission.
- OpenClaw documentation for the verified configured-agent workspace route (`workspace/skills/career-copilot`), including explicit `--agent` inspection commands.
- Clear Apache-2.0 distribution policy: ClawHub is excluded because its skill-format license is `MIT-0` and cannot preserve Career Copilot's Apache-2.0 requirement.
- Validator coverage for the new bilingual Hermes guides and consistent release version metadata in `plugin.json`, `distribution.yaml` and `SKILL.md`.

## Deliberate non-changes

- No hooks, MCP, tools, services, cron jobs, credentials, telemetry, provider configuration, network behavior or automatic external action were added.
- `draft_only` remains the default. Candidate workspaces remain user-selected, private and external to packages and Git repositories.
- This release does not claim a Hermes catalog merge, Anthropic Directory admission or ClawHub availability.
- The Claude Code artifact is released independently as `v1.0.2`, with provenance pinned to this tag and its exact commit.

## Verification required for publication

- Bundle validation and full unit suite.
- Privacy scan and synthetic demo with zero external actions and no executed network acquisition.
- Claude marketplace validation and disposable lifecycle.
- OpenClaw managed-skill lifecycle plus configured-agent workspace discovery check.
- Markdown relative-link audit, `git diff --check`, successful branch/tag CI, and remote readback of the immutable tag and release.
