# Hosts de agentes y portabilidad

English version: [docs/AGENT-HOSTS.md](../AGENT-HOSTS.md).

Career Copilot es local-first. Su núcleo portable canónico es `skills/career-copilot/`: un `SKILL.md`, scripts Python deterministas, referencias, plantillas y ejemplos sintéticos. No contiene datos de candidatos, credenciales ni estado de perfiles de host.

## Rutas de instalación soportadas

Empieza con el [prompt de instalación por defecto](INSTALL.md#método-por-defecto-instala-con-un-prompt) si tu agente puede instalar skills. El prompt es una solicitud, no evidencia de que un host nuevo sea compatible. Para instalar manualmente, consulta las alternativas por host en la tabla; sus comandos no son intercambiables.

| Host | Clasificación | Ruta de instalación | Guía |
|---|---|---|---|
| Hermes Agent | `executable_verified` | Clonar un release revisado e instalar un perfil aislado desde el checkout local. | [Hermes](HERMES.md) |
| Claude Code | `executable_verified` | Agregar el marketplace público hospedado en Git e instalar su único skill. | [Claude Code](CLAUDE_CODE.md) |
| OpenClaw | `executable_verified` | Copiar el núcleo canónico al directorio `skills/` del workspace existente del agente objetivo. | [OpenClaw](OPENCLAW.md) |
| Codex | `executable_verified` | Generar un marketplace local sólo-con-skills; no tratarlo como una ficha de directorio público. | [Codex](CODEX.md) |
| ChatGPT | `guide_only` | Leer sólo el flujo; no se afirma ejecución local ni acceso al workspace. | [Límite de hosts locales](#límite-de-hosts-locales) |

Todas las rutas ejecutables soportadas preservan un workspace privado elegido por la persona fuera de los paquetes/checkouts y de repositorios Git, empiezan en `draft_only`, exigen autorización exacta y vigente para cada acción externa y retiran sólo archivos del host. Consulta el [índice de releases](RELEASES.md) para ver las versiones del núcleo; las distribuciones fijadas por separado pueden ir por detrás.

## Matriz canónica

`contracts/host-capabilities.json` es la fuente de verdad versionada y offline para clasificar hosts. Usa JSON deliberadamente en vez de YAML para validarse con la librería estándar de Python, sin dependencias nuevas. Lee [el contrato de hosts](../../contracts/host-contract.es.md) antes de modificarla.

La matriz de Fase 1 clasifica Hermes Agent, Claude Code, OpenClaw, Codex, ChatGPT, Cursor, GitHub Copilot, Google Antigravity, Gemini CLI, Grok CLI, Cline, Roo Code, Muse Code y OpenCode. Registra sólo mecanismos de distribución documentados y URLs oficiales cuando este repositorio cuenta con una fuente aplicable. Una lista vacía de fuentes es incertidumbre, no confirmación.

Las clasificaciones significan:

- `executable_verified`: un adaptador real superó la evidencia local limpia exigida por el contrato. Leer Markdown nunca basta.
- `package_compatible_pending`: un paquete/formato podría funcionar, pero no están probados instalación limpia, descubrimiento, operación sintética y retiro.
- `native_adapter_required`: debe construirse un adaptador/layout antes de probar el host.
- `guide_only`: puede explicar el flujo, pero no afirmar ejecución local ni acceso al workspace privado.
- `not_prioritized`: no hay afirmación de compatibilidad ni compromiso de soporte.

### Resumen de evidencia

- **Hermes Agent:** `scripts/hermes_lifecycle.py` ejecuta instalación local real `file://`, enable/discover, comprobación con el loader real de la copia instalada (`skills_loaded == 1`, sin diagnósticos), operación sintética de la copia instalada, disable y retiro en un `HERMES_HOME` desechable, y verifica que sobrevivió un workspace sintético externo. Esto no implica admisión al catálogo, configuración de proveedor ni publicación.
- **Claude Code:** `scripts/claude_lifecycle.py` construye y comprueba por hashes el marketplace sólo-skill; lo valida, instala, descubre, ejecuta demo sintética desde el core instalado, deshabilita, desinstala y retira dentro de un `CLAUDE_CONFIG_DIR` desechable. Verifica un sentinel de workspace externo y reporta un skill con cero hooks/MCP/LSP. Esto no implica admisión al Directorio de Anthropic.
- **OpenClaw:** `scripts/openclaw_lifecycle.py` copia el source canónico al root de skills gestionados configurado y desechable; verifica que OpenClaw reporte la copia como `openclaw-managed`, lista y visible; ejecuta demo sintética desde la copia instalada; la retira y verifica que sobrevivió el workspace externo sintético. OpenClaw `2026.5.18` no interpretaba `openclaw skills install ./path`; el descubrimiento documentado por directorio workspace/state es la ruta soportada.
- **Codex:** `scripts/build_codex_marketplace.py` genera un marketplace local Apache-2.0 sólo-con-skills comprobado por hash. `scripts/codex_lifecycle.py` superó su lifecycle completo con gates desde este checkout canónico: preparó estado desechable restrictivo antes del login personal, agregó/descubrió el plugin local, invocó el skill instalado en un workspace sintético de sólo lectura, retiró plugin/marketplace, comprobó por hash el workspace externo y borró la autenticación temporal. No implica una ficha pública en un directorio de OpenAI.

## Límite de licencia y registry

El source y los artifactos generados de Career Copilot usan Apache-2.0. El texto sobre marketplaces/catálogos no establece publicación, ficha, cuenta, envío ni admisión. Una ruta del proveedor que imponga otra licencia no está soportada: la documentación actual de formato de skill de ClawHub declara `MIT-0`, por lo que no es una ruta de distribución Apache-2.0 para Career Copilot.

## Cómo actualizar la matriz

1. No promociones un host sólo porque entiende Markdown.
2. Añade sólo URLs oficiales que sustenten el hecho de distribución declarado; deja pendientes los hechos inciertos.
3. Mantén explícitos los requisitos locales y límites conocidos.
4. Antes de usar `executable_verified`, implementa un adaptador delgado y adjunta evidencia revisable para cada [criterio del contrato](../../contracts/host-contract.es.md#gate-ejecutable-y-evidencia), incluido un resultado real de ciclo de vida local.
5. Ejecuta `python3 scripts/validate_bundle.py` y `python3 -m unittest discover -s tests -v`. La suite sintética compartida valida el contrato; no finge que se probaron hosts no instalados.

## Límite de hosts locales

Cualquier host local ejecutable futuro debe usar Python 3.11+ para los scripts centrales y un workspace privado fuera del checkout y de todo repositorio Git. Debe iniciar en `draft_only` y exigir autorización humana actual y exacta antes de una acción externa. Retirar un paquete de host no debe retirar ese workspace privado externo.

ChatGPT permanece sólo como guía por defecto: puede preparar instrucciones revisables, pero no afirmar que ejecutó un script local, accedió a un workspace privado, revisó una vacante, actualizó un tracker, envió un mensaje o postuló.
