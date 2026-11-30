# Paquete de marketplace local para Claude Code

English version: [docs/CLAUDE_CODE.md](../CLAUDE_CODE.md).

## Evidencia actual

El generador de sólo librería estándar crea un marketplace local autocontenido fuera de este repositorio. Copia el árbol canónico `skills/career-copilot/`, comprueba cada archivo copiado con SHA-256, rechaza enlaces y nombres conocidos de estado privado/runtime, y sólo genera:

- `.claude-plugin/marketplace.json` con source relativo bajo la raíz del marketplace;
- `plugins/career-copilot/.claude-plugin/plugin.json`;
- `plugins/career-copilot/skills/career-copilot/`, una copia exacta y comprobada del núcleo canónico.

El plugin de Claude es sólo skill. Su manifiesto no declara hooks, MCP, tools, cron, telemetría, capabilities, esquema de configuración, credenciales, dependencias ni runtime.

Construye e inspecciona un paquete desechable:

```bash
python3 scripts/build_claude_marketplace.py --output "$(mktemp -d)/career-copilot-claude-marketplace"
```

`python3 -m unittest discover -s tests -v` valida JSON, nombres, forma del source local, ausencia de capabilities y equivalencia completa por hashes. El output generado queda sin trackear y debe permanecer fuera del repositorio.

## Instalación y rollback cuando exista Claude CLI

Después de revisar el output generado, usa los comandos documentados de Claude Code desde el directorio del marketplace:

```bash
claude plugin validate
claude plugin marketplace add .
claude plugin install career-copilot@career-copilot-local
claude plugin list
# Deshabilita/elimina con los comandos documentados de lifecycle de Claude Code.
```

Retirar el plugin debe borrar sólo la copia instalada por Claude. Mantén el workspace del usuario externo al marketplace, checkout y repositorios Git; retirar el plugin no debe borrarlo.

## Límite real

Esta máquina reporta `claude: command not found`. Por ello, Fase 1 completó sólo la preparación estructural local: no ejecutó `claude plugin validate`, add marketplace, install, discover, disable ni remove. Claude Code permanece `package_compatible_pending` en la matriz. No se usó Claude CLI, gestor de paquetes, solicitud de red, cuenta, login, envío al directorio de Anthropic ni publicación.
