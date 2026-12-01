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

## Lifecycle local verificado

Con Claude Code `2.1.326`, ahora pasa el lifecycle desechable:

```bash
python3 scripts/claude_lifecycle.py
```

Construye y valida el marketplace local, lo agrega a un `CLAUDE_CONFIG_DIR` desechable, instala y descubre `career-copilot@career-copilot-local`, ejecuta la demo sintética desde el núcleo **instalado**, lo deshabilita/elimina, retira el marketplace y comprueba que sobrevive el workspace privado externo sintético. `claude plugin details` reporta un skill y cero hooks, servidores MCP o servidores LSP.

El lifecycle no usa cuenta Claude, login, configuración de proveedor, envío al directorio de Anthropic ni Marketplace público. El paquete es `executable_verified` sólo para este lifecycle local probado; no implica listado público ni autorización de publicación.

## Límite de distribución revisable v0.19

`v0.19.0` hace que la versión del marketplace Claude generado siga el manifiesto portable canónico y documenta el límite de preparación de release. Un artifacto de distribución sólo puede publicarse desde un tag upstream inmutable y validado, y debe registrar ese tag exacto y su commit completo en la procedencia. Un repositorio público de artifactos o un lifecycle local exitoso **no** prueban admisión, búsqueda ni instalación desde un directorio oficial de Anthropic.
