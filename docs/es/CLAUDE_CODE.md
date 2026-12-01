# Distribución para Claude Code

Original English version: [docs/CLAUDE_CODE.md](../CLAUDE_CODE.md).

Career Copilot está disponible para Claude Code mediante un artifacto público de marketplace hospedado en Git:

- Marketplace: [`ricardo588/career-copilot-claude-marketplace`](https://github.com/ricardo588/career-copilot-claude-marketplace)
- Artifacto Agent Skills publicado vigente: [`v1.0.2`](https://github.com/ricardo588/career-copilot-claude-marketplace/releases/tag/v1.0.2)
- Core upstream canónico: Career Copilot [`v0.19.1`](https://github.com/ricardo588/career-copilot/releases/tag/v0.19.1)

El [`SOURCE.json`](https://github.com/ricardo588/career-copilot-claude-marketplace/blob/main/SOURCE.json) del artifacto registra el tag upstream inmutable y commit completo. Contiene un skill y no declara hooks, servidores MCP, servidores LSP, tools, servicios, jobs cron, credenciales, configuración de proveedor, telemetría, dependencias ni runtime.

## Instala desde el marketplace Git

Con un CLI actual de Claude Code:

```bash
claude plugin marketplace add ricardo588/career-copilot-claude-marketplace
claude plugin install career-copilot@ricardo-career-copilot --scope user
claude plugin list
claude plugin details career-copilot@ricardo-career-copilot
```

Inicia una sesión nueva de Claude Code tras instalar. Instalar no crea un workspace de candidato ni ejecuta una acción externa; proporciona explícitamente un workspace privado antes de bootstrap/onboarding.

## Deshabilita, desinstala y retira

```bash
claude plugin disable career-copilot@ricardo-career-copilot --scope user
claude plugin uninstall career-copilot@ricardo-career-copilot --scope user
claude plugin marketplace remove ricardo-career-copilot --scope user
```

Estos comandos eliminan sólo la copia instalada y registro de marketplace de Claude Code. Conserva los datos de candidato fuera del artifacto, caché/configuración de Claude y de todo repositorio Git.

## Marketplace Git público no es el Directorio de Anthropic

Este repositorio es instalable como marketplace controlado por su mantenedor. **No** es evidencia de envío, admisión, búsqueda ni instalación desde el Directorio oficial de Anthropic. La publicación en el Directorio es un proceso de proveedor distinto y requiere elegibilidad de cuenta y verificación separadas.

## Builder local y evidencia de lifecycle

El builder de sólo librería estándar puede producir un marketplace desechable y autocontenido desde el núcleo canónico:

```bash
python3 scripts/build_claude_marketplace.py \
  --output "$(mktemp -d)/career-copilot-claude-marketplace"
```

Copia `skills/career-copilot/`, verifica cada archivo copiado por SHA-256, rechaza enlaces y rutas privadas/runtime conocidas, y emite sólo el manifiesto de marketplace, un manifiesto de plugin sólo-skill y una copia comprobada del core.

Con Claude Code `2.1.326`, pasó el lifecycle desechable:

```bash
python3 scripts/claude_lifecycle.py
```

Construye, valida, agrega, instala y descubre el marketplace; ejecuta la demo sintética desde el core **instalado**; lo deshabilita, desinstala y retira; y verifica que sobrevivió un workspace privado externo sintético. `claude plugin details` reporta exactamente un skill y cero hooks, servidores MCP o servidores LSP.

El lifecycle no usa cuenta Claude, configuración de proveedor, envío al Directorio de Anthropic ni acción de red. Es evidencia ejecutable para las rutas documentadas de marketplace Git/local, no una afirmación de admisión al Directorio.
