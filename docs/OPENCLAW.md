# OpenClaw local skill evidence

Versión en español: [docs/es/OPENCLAW.md](es/OPENCLAW.md).

## Canonical package

`skills/career-copilot/` is the sole canonical OpenClaw-installable source. It contains `SKILL.md`, scripts, references, templates, and synthetic examples. There is no OpenClaw-specific copied script tree. `.openclaw/skills/career-copilot/SKILL.md` is retained only as a legacy pointer for checkout readers; it is not a self-contained installation package.

## Isolated managed-skill lifecycle

Run the lifecycle only from this checkout:

```bash
python3 scripts/openclaw_lifecycle.py
```

The script uses a disposable temporary workspace, state directory, config path, home and synthetic external private workspace. It copies the canonical source into the configured managed skill root, `<state-dir>/skills/career-copilot`, without touching the real OpenClaw state. That is the local managed-skill discovery root documented by OpenClaw.

The lifecycle then requires `openclaw skills info` to report the copy as `openclaw-managed`, visible to the model, and `openclaw skills check` to report it ready and visible. It runs the installed copy's synthetic demo, requiring zero external actions and no network execution. Finally, it removes the disposable managed copy, requires the host to report it absent, and verifies the synthetic external workspace sentinel survived.

OpenClaw `2026.5.18` still rejects the newer CLI source-install spelling `openclaw skills install ./skills/career-copilot` with `Invalid skill slug`. That limitation does not block the managed-skill lifecycle: the installed host discovers its configured state `skills/` root. The source is therefore `executable_verified` for this local managed distribution path, not for ClawHub admission or the newer CLI installer.

No ClawHub metadata, login, telemetry, gateway configuration, channel, model, credential, network, or publication is used or added.
