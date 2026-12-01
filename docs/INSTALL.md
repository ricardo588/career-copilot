# Installation overview

Versión en español: [docs/es/INSTALL.md](es/INSTALL.md).

Career Copilot has one canonical portable core, [`skills/career-copilot/`](../skills/career-copilot/), and thin host-specific distribution layouts. Choose **one** host route below; the commands are not interchangeable.

The currently released core is [`v0.19.2`](https://github.com/ricardo588/career-copilot/releases/tag/v0.19.2). All official Career Copilot artifacts are Apache-2.0. A registry that applies a different license is not an installation route for this project.

## Before installation

- Use a current release of the chosen host and Python 3.11+ for Career Copilot's deterministic scripts.
- Put the candidate workspace outside this checkout, host package/cache and all Git repositories.
- Installation never creates a candidate workspace or enables external actions. Bootstrap/onboarding needs an explicit private path.
- The default external-action mode is `draft_only`; `confirm_each_external` requires a fresh confirmation for every exact external action.

## Claude Code — public Git marketplace

**Status:** executable lifecycle verified with Claude Code `2.1.326`. This is a public Git-hosted marketplace, not an Anthropic Directory listing.

```bash
claude plugin marketplace add ricardo588/career-copilot-claude-marketplace
claude plugin install career-copilot@ricardo-career-copilot --scope user
claude plugin list
```

Start a new Claude Code session after installation. To inspect or remove it:

```bash
claude plugin details career-copilot@ricardo-career-copilot
claude plugin disable career-copilot@ricardo-career-copilot --scope user
claude plugin uninstall career-copilot@ricardo-career-copilot --scope user
claude plugin marketplace remove ricardo-career-copilot --scope user
```

Read [Claude Code distribution](CLAUDE_CODE.md) for the artifact provenance, update boundary and local-builder route.

## OpenClaw — workspace skill

**Status:** executable lifecycle verified with OpenClaw `2026.5.18` through its documented workspace/state skill discovery. Install the canonical skill in the **existing workspace of the agent that should use it**, not in a candidate workspace.

```bash
# Pin the source to the current release; choose any non-private source directory.
git clone --depth 1 --branch v0.19.2 \
  https://github.com/ricardo588/career-copilot.git "$HOME/src/career-copilot"

# Set these to the existing OpenClaw agent and its configured workspace; never use candidate data.
OPENCLAW_AGENT="your-openclaw-agent-id"
OPENCLAW_WORKSPACE="/absolute/path/to/openclaw-agent-workspace"
mkdir -p "$OPENCLAW_WORKSPACE/skills"
cp -R "$HOME/src/career-copilot/skills/career-copilot" \
  "$OPENCLAW_WORKSPACE/skills/career-copilot"

openclaw skills --agent "$OPENCLAW_AGENT" check
openclaw skills --agent "$OPENCLAW_AGENT" info career-copilot
```

For an update, replace only `$OPENCLAW_WORKSPACE/skills/career-copilot` with a reviewed newer tagged copy. For removal, delete exactly that installed skill directory; do not delete the source checkout or candidate workspace. Start a new session (or restart the Gateway if its skill snapshot has not refreshed). Read [OpenClaw distribution](OPENCLAW.md) for scope, verification and CLI-version limits.

## Hermes Agent — isolated profile

**Status:** executable lifecycle verified with Hermes Agent 0.20.0+. Clone the desired release and install the complete isolated profile from that local checkout:

```bash
git clone --depth 1 --branch v0.19.2 \
  https://github.com/ricardo588/career-copilot.git "$HOME/src/career-copilot"
hermes profile install "$HOME/src/career-copilot" \
  --name my-career-copilot --alias
hermes -p my-career-copilot setup
hermes -p my-career-copilot skills list
```

Then choose a private workspace and start onboarding. The full setup, update and removal boundary is in [Hermes Agent distribution](HERMES.md). A direct profile install is independent of Hermes catalog admission.

## Codex — local skill-only marketplace

**Status:** executable lifecycle verified from this canonical checkout with an Apache-2.0 local builder and gated disposable state. It is not a public OpenAI directory listing.

```bash
cd "$HOME/src/career-copilot"
OUTPUT="$(mktemp -d)/career-copilot-codex-marketplace"
python3 scripts/build_codex_marketplace.py --output "$OUTPUT"
codex plugin marketplace add "$OUTPUT"
codex plugin add career-copilot@career-copilot-local
```

Use [Codex distribution](CODEX.md) for the required disposable-state controls, personal login boundary, safe lifecycle, update and removal instructions.

## ChatGPT — guidance only

ChatGPT can use the workflow guidance, but this repository does not claim that ChatGPT installs a local skill, executes scripts, or accesses a private workspace. Read [host support and portability](AGENT-HOSTS.md#local-host-boundary).

## Unsupported registry route: ClawHub

Do not install Career Copilot from ClawHub. Its current skill-format documentation declares `MIT-0`; that conflicts with Career Copilot's Apache-2.0 requirement. The supported OpenClaw route is the workspace-skill installation above.

## Verify the source before use

```bash
cd "$HOME/src/career-copilot"
python3 scripts/validate_bundle.py
python3 -m unittest discover -s tests -v
python3 skills/career-copilot/scripts/privacy_scan.py .
```

The synthetic demo is safe to run only in a temporary output directory and must report zero external actions:

```bash
OUTPUT_DIR="$(mktemp -d)/career-copilot-demo"
python3 skills/career-copilot/scripts/run_synthetic_demo.py --output-dir "$OUTPUT_DIR"
```
