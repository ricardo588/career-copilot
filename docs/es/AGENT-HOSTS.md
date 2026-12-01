# Hosts de agentes y portabilidad

English version: [docs/AGENT-HOSTS.md](../AGENT-HOSTS.md).

Career Copilot es local-first. Su núcleo portable canónico es `skills/career-copilot/`: un `SKILL.md`, scripts Python deterministas, referencias, plantillas y ejemplos sintéticos. No contiene datos de candidatos, credenciales ni estado de perfiles de host.

## Matriz canónica

`contracts/host-capabilities.json` es la fuente de verdad versionada y offline para clasificar hosts. Usa JSON deliberadamente en vez de YAML para validarse con la librería estándar de Python, sin dependencias nuevas. Lee [el contrato de hosts](../../contracts/host-contract.es.md) antes de modificarla.

La matriz de Fase 1 clasifica Hermes Agent, Claude Code, OpenClaw, ChatGPT, Cursor, Codex/ChatGPT Plugins, GitHub Copilot, Google Antigravity, Gemini CLI, Grok CLI, Cline, Roo Code, Muse Code y OpenCode. Registra sólo mecanismos de distribución documentados y URLs oficiales cuando este repositorio cuenta con una fuente aplicable. Una lista vacía de fuentes es incertidumbre, no confirmación.

Las clasificaciones significan:

- `executable_verified`: un adaptador real superó la evidencia local limpia exigida por el contrato. Leer Markdown nunca basta.
- `package_compatible_pending`: un paquete/formato podría funcionar, pero no están probados instalación limpia, descubrimiento, operación sintética y retiro.
- `native_adapter_required`: debe construirse un adaptador/layout antes de probar el host.
- `guide_only`: puede explicar el flujo, pero no afirmar ejecución local ni acceso al workspace privado.
- `not_prioritized`: no hay afirmación de compatibilidad ni compromiso de soporte.

Hermes Agent es `executable_verified`: `scripts/hermes_lifecycle.py` ejecuta su ciclo real local `file://` de install, enable/discover, verificación con el loader real de la copia instalada (`skills_loaded == 1`, sin diagnósticos), operación sintética de la copia instalada, disable y remove en un `HERMES_HOME` desechable, y comprueba que sobrevivió un workspace externo sintético. Esto no implica admisión al catálogo, configuración de proveedor ni publicación.

Claude Code es `executable_verified`: `scripts/claude_lifecycle.py` construye y comprueba por hashes el marketplace local sólo-skill, después lo valida, instala, descubre, ejecuta la demo sintética desde el núcleo instalado, lo deshabilita, desinstala y retira dentro de un `CLAUDE_CONFIG_DIR` desechable. El lifecycle comprueba un sentinel de workspace externo y reporta un skill con cero hooks/MCP/LSP. Lee [paquete de marketplace local para Claude Code](CLAUDE_CODE.md).

OpenClaw es `executable_verified`: `scripts/openclaw_lifecycle.py` copia el source canónico al root de skills gestionados configurado y desechable; verifica que OpenClaw reporte la copia como `openclaw-managed`, lista y visible; ejecuta la demo sintética desde la copia instalada; la retira y confirma que sobrevivió el workspace externo sintético. El CLI `2026.5.18` instalado aún no interpreta el formato más nuevo `openclaw skills install ./path`, pero sí descubre su root de estado `skills/`. No intervienen registry, ClawHub, gateway, login, credenciales, proveedor, canal, modelo, red ni publicación. Lee [evidencia local de skill OpenClaw](OPENCLAW.md).

## Cómo actualizar la matriz

1. No promociones un host sólo porque entiende Markdown.
2. Añade sólo URLs oficiales que sustenten el hecho de distribución declarado; deja pendientes los hechos inciertos.
3. Mantén explícitos los requisitos locales y límites conocidos.
4. Antes de usar `executable_verified`, implementa un adaptador delgado y adjunta evidencia revisable para cada [criterio del contrato](../../contracts/host-contract.es.md#gate-ejecutable-y-evidencia), incluido un resultado real de ciclo de vida local.
5. Ejecuta `python3 scripts/validate_bundle.py` y `python3 -m unittest discover -s tests -v`. La suite sintética compartida valida el contrato; no finge que se probaron hosts no instalados.

El texto de marketplace en la matriz es documentación, no publicación, ficha, cuenta, envío ni admisión. La Fase 1 no agrega runtime de host, MCP, hooks, red, telemetría, dependencia, permiso, acción de cuenta ni publicación externa.

## Límite de hosts locales

Cualquier host local ejecutable futuro debe usar Python 3.11+ para los scripts centrales y un workspace privado fuera del checkout y de todo repositorio Git. Debe iniciar en `draft_only` y exigir autorización humana actual y exacta antes de una acción externa. Retirar un paquete de host no debe retirar ese workspace privado externo.

ChatGPT permanece sólo como guía por defecto: puede preparar instrucciones revisables, pero no afirmar que ejecutó un script local, accedió a un workspace privado, revisó una vacante, actualizó un tracker, envió un mensaje o postuló.
