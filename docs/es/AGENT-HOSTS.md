# Hosts de agentes y portabilidad

English version: [docs/AGENT-HOSTS.md](../AGENT-HOSTS.md).

Career Copilot es local-first. Su núcleo portable canónico es `skills/career-copilot/`: un `SKILL.md`, scripts Python deterministas, referencias, plantillas y ejemplos sintéticos. No contiene datos de candidatos, credenciales ni estado de perfiles de host.

## Matriz canónica

`contracts/host-capabilities.json` es la fuente de verdad versionada y offline para clasificar hosts. Usa JSON deliberadamente en vez de YAML para validarse con la librería estándar de Python, sin dependencias nuevas. Lee [el contrato de hosts](../../contracts/host-contract.es.md) antes de modificarla.

La matriz de Fase 0 clasifica Hermes Agent, Claude Code, OpenClaw, ChatGPT, Cursor, Codex/ChatGPT Plugins, GitHub Copilot, Google Antigravity, Gemini CLI, Grok CLI, Cline, Roo Code, Muse Code y OpenCode. Registra sólo mecanismos de distribución documentados y URLs oficiales cuando este repositorio cuenta con una fuente aplicable. Una lista vacía de fuentes es incertidumbre, no confirmación.

Las clasificaciones significan:

- `executable_verified`: un adaptador real superó la evidencia local limpia exigida por el contrato. Leer Markdown nunca basta.
- `package_compatible_pending`: un paquete/formato podría funcionar, pero no están probados instalación limpia, descubrimiento, operación sintética y retiro.
- `native_adapter_required`: debe construirse un adaptador/layout antes de probar el host.
- `guide_only`: puede explicar el flujo, pero no afirmar ejecución local ni acceso al workspace privado.
- `not_prioritized`: no hay afirmación de compatibilidad ni compromiso de soporte.

La Fase 0 aún no tiene entradas `executable_verified`. Los artefactos locales existentes de Hermes, Claude Code y OpenClaw siguen disponibles para su uso documentado, pero esta fase no los trata como soporte cross-host verificado por ciclo de vida.

## Cómo actualizar la matriz

1. No promociones un host sólo porque entiende Markdown.
2. Añade sólo URLs oficiales que sustenten el hecho de distribución declarado; deja pendientes los hechos inciertos.
3. Mantén explícitos los requisitos locales y límites conocidos.
4. Antes de usar `executable_verified`, implementa un adaptador delgado y adjunta evidencia revisable para cada [criterio del contrato](../../contracts/host-contract.es.md#gate-ejecutable-y-evidencia), incluido un resultado real de ciclo de vida local.
5. Ejecuta `python3 scripts/validate_bundle.py` y `python3 -m unittest discover -s tests -v`. La suite sintética compartida valida el contrato; no finge que se probaron hosts no instalados.

El texto de marketplace en la matriz es documentación, no publicación, ficha, cuenta, envío ni admisión. La Fase 0 no agrega runtime de host, MCP, hooks, red, telemetría, dependencia, permiso ni adaptador.

## Límite de hosts locales

Cualquier host local ejecutable futuro debe usar Python 3.11+ para los scripts centrales y un workspace privado fuera del checkout y de todo repositorio Git. Debe iniciar en `draft_only` y exigir autorización humana actual y exacta antes de una acción externa. Retirar un paquete de host no debe retirar ese workspace privado externo.

ChatGPT permanece sólo como guía por defecto: puede preparar instrucciones revisables, pero no afirmar que ejecutó un script local, accedió a un workspace privado, revisó una vacante, actualizó un tracker, envió un mensaje o postuló.
