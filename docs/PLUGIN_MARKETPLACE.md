<a name="hermes-marketplace-plugin-package"></a>

# Official Hermes catalog plugin

[Versión en español](es/PLUGIN_MARKETPLACE.md)

The [official catalog entry](https://github.com/NousResearch/hermes-agent/blob/main/plugin-catalog/career-copilot.yaml) lists `career-copilot` at version `0.17.0`, commit `0d7940d0fe5ef0d9ddafff392a4a84b73b863c6b`, with Hermes `>=0.22.2`. The [inclusion PR](https://github.com/NousResearch/hermes-agent/pull/160502) was merged. The catalog **does not automatically install the latest core**. For the current core referenced by this checkout, follow the [isolated profile guide](HERMES.md).

## Package layout

The portable Agent Plugins v1 package uses [`plugin.json`](../plugin.json) and the [one canonical core](../skills/career-copilot/). It is skill-only: it registers no tools, hooks, MCP, services, or telemetry, and does not configure a provider or request credentials at installation.

## Install, enable, disable, and remove

These are the catalog-route commands. Reading back the public entry is not a live catalog-install test. Open a new session to discover the enabled skill.

```bash
hermes plugins install career-copilot
hermes plugins enable career-copilot
hermes plugins disable career-copilot
hermes plugins remove career-copilot
```

## Coexistence and namespaces

The plugin exposes the skill under its own namespace. It does not replace a complete profile or a separately installed skills.sh skill, and it does not sync state with either. The root `config.yaml` belongs only to the complete profile route.

## Privacy, actions, and optional integrations

The plugin does not choose or create a candidate workspace. Confirm a private path outside Git and the installation before first use. See the [user guide](USER-GUIDE.md) and [privacy policy](PRIVACY.md).

## Rollback and uninstall protection

Disabling hides the plugin; removal deletes only the package files. Manage and back up your private workspace separately.

## Validation is not catalog admission

Local validation verifies a package; it does not publish or update the catalog entry. A new pin requires a reviewed release and a separate PR. See the [catalog update procedure](../catalog-submission/README.md).
