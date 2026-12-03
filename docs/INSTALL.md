<a name="installation-overview"></a>

# Choose where to install Career Copilot

[Versión en español](es/INSTALL.md)

Your **host** is the assistant you use to run Career Copilot. Choose one route. Once you verify the installation, return to the [step-by-step user guide](USER-GUIDE.md).

## Before installation

You need the host and Python 3.11+ for the local scripts. Keep your private workspace outside Git and separate from the installation.

## Claude Code — public Git marketplace

If you already use Claude Code, follow its [installation guide](CLAUDE_CODE.md). The Git-hosted marketplace is versioned separately and is not an Anthropic Directory listing.

## OpenClaw — workspace skill

If you already have an OpenClaw agent, follow the [workspace-skill installation guide](OPENCLAW.md).

## Hermes Agent — isolated profile

For a dedicated profile, follow the [reviewed-tag installation guide](HERMES.md). The [Hermes catalog](PLUGIN_MARKETPLACE.md) distributes a separate package with its own pin.

## Codex — local skill-only marketplace

If you already use Codex CLI, follow the [local marketplace guide](CODEX.md). It is not an OpenAI directory listing.

## ChatGPT — guidance only

See the [host boundary](AGENT-HOSTS.md#local-host-boundary). ChatGPT is not an installation route and does not give access to your local files.

## Unsupported registry route: ClawHub

ClawHub is not a supported distribution route. See the [license boundary](AGENT-HOSTS.md#license-and-registry-boundary).

## Verify the source before use

Check the version and skill discovery as described in your host guide before using private files. For project maintenance, see [technical verification](DEMO.md).
