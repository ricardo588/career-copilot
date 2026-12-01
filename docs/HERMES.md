# Install with Hermes Agent

Versión en español: [docs/es/HERMES.md](es/HERMES.md).

This is the Hermes-specific adapter. For Claude Code or OpenClaw, use the [installation overview](INSTALL.md) and their host guide instead; host commands are not interchangeable.

## What this route installs

This route installs the complete, isolated Career Copilot profile: profile configuration, documentation and the canonical `career-copilot` skill. It is not a Hermes Marketplace/catalog install. The profile-install lifecycle has been verified locally with Hermes Agent 0.20.0+; catalog admission is a separate human-review process.

Installation does not create a candidate workspace, configure a provider, or take an external action.

## Requirements

- Hermes Agent 0.20.0 or newer
- Python 3.11 or newer
- Git
- A Hermes model provider configured by the user before chatting
- A private candidate-workspace location outside the checkout and Hermes profile directory

Verify the local tools:

```bash
hermes --version
python3 --version
git --version
```

## Install a pinned release

Clone the desired immutable release. The example uses the current released core, `v0.19.0`.

```bash
git clone --depth 1 --branch v0.19.0 \
  https://github.com/ricardo588/career-copilot.git "$HOME/src/career-copilot"

hermes profile install "$HOME/src/career-copilot" \
  --name my-career-copilot --alias

hermes -p my-career-copilot setup
hermes -p my-career-copilot config migrate
hermes -p my-career-copilot skills list
```

Confirm that `career-copilot` is available before starting a chat. Do not present `hermes plugins install career-copilot` as a current catalog command: it becomes valid only after a separately reviewed catalog admission.

## Create a private workspace and start onboarding

Choose a location that is not the clone, not the installed profile, and not any Git repository:

```bash
SKILL_DIR="$HOME/.hermes/profiles/my-career-copilot/skills/career-copilot"
WORKSPACE="$HOME/Documents/CareerCopilot"
python3 "$SKILL_DIR/scripts/bootstrap_workspace.py" --workspace "$WORKSPACE"
python3 "$SKILL_DIR/scripts/onboarding.py" --workspace "$WORKSPACE" start
hermes -p my-career-copilot chat -s career-copilot
```

Suggested first message:

> Continue my Career Copilot onboarding. First ask whether I already have a CV; if I do, extract supported information locally and ask me to confirm or correct it. Then ask one short section at a time for anything missing, checkpoint every confirmed answer, and keep the default draft-only mode.

`draft_only` blocks external actions. A user may explicitly choose `confirm_each_external`, but every exact action and destination still needs fresh confirmation. For a profile that must never change modes, initialize with `start --lock-draft-only`.

## Update and remove safely

For an update, clone the newer reviewed tag into a separate source directory, install it into a disposable test profile, and verify it before replacing a working profile:

```bash
git clone --depth 1 --branch <reviewed-tag> \
  https://github.com/ricardo588/career-copilot.git "$HOME/src/career-copilot-test"
hermes profile install "$HOME/src/career-copilot-test" \
  --name career-copilot-upgrade-test
hermes -p career-copilot-upgrade-test skills list
```

Profile/package removal must remove only host-managed installation files. The candidate workspace remains deliberately external and must not be removed, migrated, or inspected by lifecycle commands.

## Verify isolation

- Candidate state exists only under the chosen private workspace.
- A source CV stays at its user-chosen local path and is never copied into the checkout or profile.
- No CV, contacts, compensation data or credentials appear in the checkout.
- External integrations remain disabled until the user configures and authorizes them.

See [host evidence](AGENT-HOSTS.md), [privacy](PRIVACY.md) and [troubleshooting](TROUBLESHOOTING.md).
