<a name="installation-overview"></a>

# Choose where to install Career Copilot

[Versión en español](es/INSTALL.md)

Your **host** is the agent environment where you use Career Copilot. Start with the prompt below if you already have an agent that can install skills. Otherwise, pick one of the alternative methods. Once you verify the installation, return to the [step-by-step user guide](USER-GUIDE.md).

## Before installation

You need a host that supports installing skills, and Python 3.11+ if you want to run the local scripts. Keep your private workspace outside Git and separate from the installation.

## Default: install with a prompt

Paste this prompt into the agent session for the profile or project where you want to use Career Copilot. It asks the agent to install the [latest stable GitHub release](https://github.com/ricardo588/career-copilot/releases/latest) using its own documented method, without starting onboarding or touching your private files. No command is shared across all hosts: the prompt works as an installation request, not a guarantee that your host can carry it out.

```text
Install only the Career Copilot skill from its official repository:
https://github.com/ricardo588/career-copilot

1. Identify your actual agent host, its version if observable, and the narrowest suitable installation scope for this session. Use its documented native installation method. Do not guess commands or paths.
2. Find the latest published stable GitHub release (not a draft or prerelease) and resolve its tag to the full commit SHA. Use that exact revision, not main, a fork, or a catalog entry pinned to a different release.
3. Review the package before installing. Use the complete skills/career-copilot/ directory, including its resources, or an official host package whose source matches that commit. Do not install only SKILL.md or a full agent profile. Stop if you cannot verify the source or if the install requires additional permissions, dependencies, hooks, MCP servers or broader configuration.
4. Install only the skill in the intended scope. If the same revision is already installed and available there, verify it without making changes. Ask me before replacing any different or unrecognized copy.
5. Verify that the host recognizes the installed skill in the intended scope and that its source matches the release. Report host, scope, version, commit and what you actually verified. If you cannot install or verify, explain the blocker and give the documented next step. Reading or downloading files is not installation.

Do not run the skill or start onboarding. Do not access my CV, credentials or private workspace, enable integrations, create scheduled tasks or bypass host protections.
```

Review any native approval dialog before accepting it. If the agent cannot install the skill or cannot verify the version, try one documented alternative below rather than repeating the prompt or approving broader access.

## Alternative installation methods

Use one of these if you prefer a manual setup, your agent cannot install directly, or you need a dedicated profile. Some distributions are versioned separately; check the version they actually install.

### Claude Code — public Git marketplace

If you already use Claude Code, follow its [installation guide](CLAUDE_CODE.md). The Git-hosted marketplace is versioned separately and is not an Anthropic Directory listing.

### OpenClaw — workspace skill

If you already have an OpenClaw agent, follow the [workspace-skill installation guide](OPENCLAW.md).

### Hermes Agent — isolated profile or community catalog

<a name="hermes-agent--isolated-profile"></a>

For a dedicated profile, follow the [reviewed-tag installation guide](HERMES.md). The [Hermes catalog](PLUGIN_MARKETPLACE.md) distributes a separate package with its own pin.

### Codex — local skill-only marketplace

Use the [release ZIP in Codex within ChatGPT Desktop on macOS](CODEX.md#install-in-chatgpt-desktop-on-macos), or follow the [Codex CLI marketplace guide](CODEX.md). Neither route uses the public OpenAI plugin directory.

## ChatGPT — guidance only

See the [host boundary](AGENT-HOSTS.md#local-host-boundary). ChatGPT outside the Codex surface is not an installation route for this skill.

## Unsupported registry route: ClawHub

ClawHub is not a supported distribution route. See the [license boundary](AGENT-HOSTS.md#license-and-registry-boundary).

## Verify the source before use

Check the version and skill discovery as described in your host guide before using private files. For project maintenance, see [technical verification](DEMO.md).
