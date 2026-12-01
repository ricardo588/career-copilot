# OpenClaw distribution

Versión en español: [docs/es/OPENCLAW.md](es/OPENCLAW.md).

## Supported installation route: workspace skill

Career Copilot's canonical OpenClaw source is [`skills/career-copilot/`](../skills/career-copilot/). OpenClaw discovers a `SKILL.md` anywhere below an agent workspace's `skills/` directory. Install a reviewed release into the **existing OpenClaw agent workspace that should use Career Copilot**; never use a candidate workspace as the agent workspace.

```bash
# Keep the source checkout outside candidate data and pin it to a reviewed release.
git clone --depth 1 --branch v0.19.1 \
  https://github.com/ricardo588/career-copilot.git "$HOME/src/career-copilot"

# These must name the existing target OpenClaw agent and its configured workspace.
OPENCLAW_AGENT="your-openclaw-agent-id"
OPENCLAW_WORKSPACE="/absolute/path/to/openclaw-agent-workspace"
mkdir -p "$OPENCLAW_WORKSPACE/skills"
cp -R "$HOME/src/career-copilot/skills/career-copilot" \
  "$OPENCLAW_WORKSPACE/skills/career-copilot"

openclaw skills --agent "$OPENCLAW_AGENT" check
openclaw skills --agent "$OPENCLAW_AGENT" info career-copilot
```

Start a new session after the skill appears. If a running Gateway retains an old skill snapshot, restart it before testing the new copy.

For an update, clone a newer reviewed tag and replace only `$OPENCLAW_WORKSPACE/skills/career-copilot`. For removal, delete exactly that installed directory. Neither operation may delete the source checkout or an external candidate workspace.

## Scope and safety boundary

The installed skill must retain the same portable policy as the canonical core:

- Candidate data stays in a private workspace outside the source checkout and every Git repository.
- Installation/discovery does not create that workspace, configure a model/provider/channel/gateway, log in, or make a network request.
- The external-action default is `draft_only`; every external action requires current exact human authorization.
- Removing the skill removes only the copied host skill, not a candidate workspace.

`.openclaw/skills/career-copilot/SKILL.md` in this checkout is a legacy pointer for readers. It is not a self-contained installation package.

## Why this is the documented route

OpenClaw's current skills documentation specifies workspace `skills/`, project `.agents/skills`, personal, managed/state and extra-directory discovery roots. The workspace route above keeps the scope explicit and needs neither a registry nor a global installation.

The installed OpenClaw `2026.5.18` did not accept the newer `openclaw skills install ./skills/career-copilot` source-install spelling (`Invalid skill slug`). That limitation does not affect documented directory discovery, and this project does not claim that command as an installation method.

## Isolated lifecycle evidence

From this checkout, the deterministic lifecycle validates the managed-state discovery route without touching real OpenClaw state:

```bash
python3 scripts/openclaw_lifecycle.py
```

It creates disposable workspace, state, config, home and synthetic external-workspace paths; copies the canonical source to `OPENCLAW_STATE_DIR/skills/career-copilot`; requires `openclaw skills info`/`check` to report the installed copy as `openclaw-managed`, ready and visible; runs the installed-copy synthetic demo; removes the copy; and checks that the external workspace sentinel survived. The lifecycle uses no registry, ClawHub login, credential, provider, channel, model, Gateway configuration, telemetry, network action or publication.

## ClawHub is intentionally unsupported

ClawHub's current skill-format documentation declares `MIT-0`. Career Copilot requires Apache-2.0, so ClawHub cannot be an Apache-2.0 distribution path. Use the workspace-skill installation above instead.
