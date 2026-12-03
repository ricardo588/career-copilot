# Career Copilot 0.20.0 — readiness checklist

Spanish version: [docs/es/ROADMAP-0.20.0.md](es/ROADMAP-0.20.0.md).

This core release adds a bilingual, read-only checklist for a private workspace. It reports what is ready, missing, unverified, or not applicable, then recommends one next step.

From the local `skills/career-copilot` directory:

```bash
python3 -B scripts/onboarding.py --workspace "$WORKSPACE" readiness --lang en
# If no workspace has been chosen:
python3 -B scripts/readiness.py --lang en
```

- A registered CV is not a reviewed CV. Review confirmation applies only to the current run and is not saved. The checklist reports story counts, not story text.
- `--goal vacancy` and `--goal interview` let a person with a reviewed CV take a direct path without first completing the story bank or connecting services.
- The report checks local setup and destinations, separates installed, enabled, and available host evidence, and does not verify access to configured optional integrations. It does not modify files or connect to a service.
- No change to ChatGPT's guidance-only status, marketplace pins, external-action policy, or existing workspace data.

See the [checklist reference](../skills/career-copilot/references/onboarding.md#read-only-readiness-checklist) for options and limits.