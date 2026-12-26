# Codex local plugin distribution

Versión en español: [docs/es/CODEX.md](es/CODEX.md).

Career Copilot can be generated as a **local, skill-only Codex plugin marketplace** from the canonical core. This route is Apache-2.0, contains no MCP server, hooks, apps, telemetry, credentials or candidate data, and is not a public marketplace listing.

## Install in ChatGPT Desktop on macOS

1. Download the `career-copilot-codex-desktop-<tag>.zip` and `SHA256SUMS` from the same [latest stable release](https://github.com/ricardo588/career-copilot/releases/latest). Verify with `shasum -a 256 -c SHA256SUMS` in the download folder, then unzip into a permanent location. Keep the extracted marketplace separate from your private workspace. Python 3.11+ is required for the Radar.
2. Open **Codex** in ChatGPT Desktop on macOS. Add the extracted `career-copilot-codex-desktop` folder as a local project. Restart the app if necessary. In **Plugins**, select **Career Copilot Local**, then **Career Copilot → Install**. If the source is not discovered, follow the explicit `codex plugin marketplace add` command below with `OUTPUT` set to the extracted folder, then reopen **Plugins**. Do not install any unrelated plugin or connect a service for this check.
3. Start a new Codex chat. Ask it to run the installed skill's `scripts/radar_search.py` on `examples/synthetic/radar-search-config.json` using Python 3.11+, **without `--fetch`** and without connectors or writes. Check the actual tool result: `status: planned`, two fictional endpoints, zero outbound GET attempts and no tracker mutation. Codex model inference uses the host service; this preview does not query either job board.
4. To remove it, open **Plugins → Installed → Career Copilot → Uninstall** and confirm it disappears from Installed. If you explicitly registered the marketplace, remove that source separately as shown below. Do not delete your private workspace.

This path targets **Codex in ChatGPT Desktop**, not ChatGPT/Work, browser chat, or the OpenAI public plugin directory.

Maintainers can build the release assets from a clean checkout with `python3 -B scripts/package_codex_desktop.py --output /path/to/new-output-directory`.

## Status and boundary

The current checkout includes a reproducible marketplace builder and a gated local lifecycle. The lifecycle requires a **personal ChatGPT login** to invoke Codex, so its setup is intentionally two-stage: the script prepares restrictive disposable state; the person completes browser login; the script then runs the synthetic operation and deletes the temporary authentication.

This is local executable evidence only. It does not establish a public OpenAI plugin-directory submission, approval, discoverability, vendor endorsement or a hosted Career Copilot installation.

## Requirements

- A reviewed Career Copilot checkout and Python 3.11+.
- Codex CLI on `PATH`.
- A ChatGPT login completed personally in the disposable state when running the lifecycle.
- A private candidate workspace outside the checkout, Codex plugin/cache state and every Git repository.

Never paste a password, OAuth code or API key into a prompt, issue or chat. The lifecycle uses ChatGPT login only; it does not accept or require an API key.

## Generate a local marketplace

```bash
cd "$HOME/src/career-copilot"
OUTPUT="$(mktemp -d)/career-copilot-codex-marketplace"
python3 scripts/build_codex_marketplace.py --output "$OUTPUT"
```

The output contains:

```text
career-copilot-codex-marketplace/
├── .agents/plugins/marketplace.json
├── plugins/career-copilot/
│   ├── plugin.json
│   └── skills/career-copilot/   # hash-verified copy of canonical core
├── LICENSE                      # Apache-2.0
└── SOURCE.json                  # source version/revision provenance
```

To add this local marketplace for your own normal Codex configuration, use the Codex CLI and then install the plugin:

```bash
codex plugin marketplace add "$OUTPUT"
codex plugin add career-copilot@career-copilot-local
codex plugin list --json
```

For removal, remove only the host-managed plugin and marketplace. Do **not** remove a separate candidate workspace:

```bash
codex plugin remove career-copilot@career-copilot-local
codex plugin marketplace remove career-copilot-local
```

## Reproducible gated lifecycle

The lifecycle intentionally disables optional external surfaces *before* login:

- apps and account connectors;
- remote plugin catalog;
- hooks;
- subagents;
- web search.

It creates a synthetic workspace only, invokes the installed skill through `codex exec` with a read-only sandbox, validates structured output and the command trace, removes the plugin/marketplace, checks the workspace hashes, then deletes its entire temporary root including the temporary authentication.

```bash
cd "$HOME/src/career-copilot"
ROOT="$(mktemp -d)/career-copilot-codex-lifecycle"
python3 scripts/codex_lifecycle.py --prepare --root "$ROOT"

# Run the exact command printed by --prepare and complete the browser login yourself.
# It will be equivalent to:
CODEX_HOME="$ROOT/codex-home" codex login

# Only after `codex login status` says Logged in:
python3 scripts/codex_lifecycle.py --run --root "$ROOT"
```

If login fails or you decide not to continue, delete the disposable state without running the model:

```bash
python3 scripts/codex_lifecycle.py --cleanup --root "$ROOT"
```

The model inference request to Codex/ChatGPT is necessary for the synthetic Codex operation. The lifecycle prohibits and verifies no web search, app/connector, MCP, other-plugin, Git, external Career Copilot action or workspace write occurs.

## Safety limits

- Do not weaken the generated `config.toml` controls before the lifecycle runs.
- The lifecycle refuses a login state that already has installed plugins, because it cannot prove an account connector cannot participate.
- The lifecycle uses a synthetic workspace only; it is not a safe way to probe a real candidate workspace.
- The generated artifact is local. Publication, directory submission, terms acceptance and any public registry action each require separate authorization.

## Verification

```bash
python3 scripts/validate_bundle.py
python3 -m unittest tests/test_codex_marketplace.py tests/test_codex_lifecycle.py -v
```

Official references:

- [OpenAI: Build skills](https://developers.openai.com/codex/build-skills)
- [OpenAI: Package your plugin](https://developers.openai.com/plugins/build/plugins)
- [OpenAI: Codex CLI](https://developers.openai.com/codex/cli)
- [OpenAI: Managed configuration](https://developers.openai.com/codex/enterprise/managed-configuration)