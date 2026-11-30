# OpenClaw local skill evidence

Versión en español: [docs/es/OPENCLAW.md](es/OPENCLAW.md).

## Canonical package

`skills/career-copilot/` is the sole canonical OpenClaw-installable source. It contains `SKILL.md`, scripts, references, templates, and synthetic examples. There is no OpenClaw-specific copied script tree. `.openclaw/skills/career-copilot/SKILL.md` is retained only as a legacy pointer for checkout readers; it is not a self-contained installation package.

## Isolated lifecycle probe

Run the capability probe only from this checkout:

```bash
python3 scripts/openclaw_lifecycle.py
```

The script uses a disposable temporary workspace, state directory, config path, and synthetic external private workspace. It then tests the documented relative local source form `openclaw skills install ./skills/career-copilot` directly in that disposable state. A parser-level rejection is evidence that this installed CLI cannot execute a local-source lifecycle; it does not justify trying a registry, gateway, login, search, publish, or network fallback.

On this machine, OpenClaw `2026.5.18` rejects the documented local source with `Invalid skill slug: ./skills/career-copilot`. The required local source lifecycle therefore cannot be executed safely with this installed CLI version. The probe verifies no skill was created, preserves its synthetic external workspace, and leaves no temporary state/config/workspace after cleanup.

OpenClaw remains `package_compatible_pending`. This is not replaced by a filesystem copy test. No ClawHub metadata, login, telemetry, gateway configuration, channel, model, credential, network, or publication was added.
