# Career Copilot 0.18.0 — Hermes skill-path compatibility release

Spanish version: [docs/es/ROADMAP-0.18.0.md](es/ROADMAP-0.18.0.md).

## Release scope

`v0.18.0` removes the unresolved `${HERMES_SKILL_DIR}` shell placeholder from the portable core's documented local commands. The commands now use the skill-relative `scripts/...` paths packaged with the canonical skill, avoiding an undeclared host-injected environment dependency.

- The canonical core remains `skills/career-copilot/`; no alternate workflow tree is added.
- Package, distribution and skill metadata consistently declare `0.18.0`.
- Release validation now checks that the portable manifest, distribution descriptor and skill frontmatter agree on one semantic version, instead of embedding a stale release number in test code.
- Historical 0.16.0 and 0.17.0 release notes retain their original paths and cross-links.

## Safety invariants retained

- Candidate workspaces remain explicit, private and outside the repository and distributed skill.
- `draft_only` remains the default. No command in this release authenticates, contacts, submits, publishes or mutates a real candidate pipeline.
- The distribution remains skill-only: no credentials, telemetry, hooks, MCP server, service, cron, install-time networking or host runtime is added.

## Release verification

```bash
python3 scripts/validate_bundle.py
python3 -m unittest discover -s tests -v
python3 skills/career-copilot/scripts/privacy_scan.py .
python3 skills/career-copilot/scripts/run_synthetic_demo.py --output-dir <temporary-directory>
hermes plugins doctor . --ci
python3 -m compileall -q scripts contracts tests skills/career-copilot/scripts
git diff --check
```

## Explicit non-claims

`v0.18.0` does not publish to ClawHub, admit a Hermes catalog entry, create a workspace, install a host runtime, configure a provider or make a candidate-facing external action. A Git tag and GitHub Release are repository publication only; every external directory or catalog action requires separate authorization and verification.
