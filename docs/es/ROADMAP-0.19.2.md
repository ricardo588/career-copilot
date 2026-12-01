# Career Copilot 0.19.2 — release de lifecycle local Codex verificado

English version: [docs/ROADMAP-0.19.2.md](../ROADMAP-0.19.2.md).

`v0.19.2` agrega una ruta local Apache-2.0 de distribución para Codex generada desde el núcleo portable canónico. Es un release de soporte ejecutable local, no una ficha pública de directorio de plugins de OpenAI.

## Incluye

- `scripts/build_codex_marketplace.py` construye un marketplace local sólo-con-skills con manifest portable, licencia Apache-2.0, procedencia `SOURCE.json` y una copia comprobada por hash de `skills/career-copilot/`.
- `scripts/codex_lifecycle.py` realiza un lifecycle con gates y dos etapas: prepara un `CODEX_HOME` desechable con apps, plugins remotos, hooks, subagentes y búsqueda web deshabilitados; la persona completa el login; luego el script instala, descubre, invoca y retira el plugin local.
- La operación sintética invoca el skill instalado con `codex exec --ephemeral --sandbox read-only`, salida JSON estructurada, inspección de trace de comandos y comprobación por hash de un workspace sintético externo.
- El lifecycle rechaza plugins Codex preinstalados después del login, elimina sólo el plugin/marketplace local de prueba, verifica el retiro y borra la autenticación temporal junto con la raíz desechable.
- Las pruebas cubren equivalencia del builder, rechazo de outputs/links inseguros, configuración restrictiva de lifecycle, manejo seguro de warnings de Codex en stderr y comprobaciones `.git` de sólo lectura.
- La documentación bilingüe de instalación Codex y el contrato de capacidades de host ahora clasifican Codex local como `executable_verified`.

## No-cambios deliberados

- No se agregó submission al directorio público de OpenAI, ficha de marketplace, admisión del proveedor, creación de cuenta, aceptación de términos ni ruta de publicación externa.
- No se distribuyen servidor MCP, hooks, conector de app, telemetría, credencial, API key, datos de candidato ni estado de workspace privado.
- La conexión de inferencia hacia Codex/ChatGPT es necesaria para la operación sintética del modelo; el lifecycle prohíbe y verifica que no se use web search, apps/conectores, MCP, otro plugin, acción Git, acción externa de Career Copilot ni escritura de workspace.
- `draft_only`, autorización humana explícita por acción y el límite del workspace privado permanecen sin cambios.
- El artifacto marketplace existente de Claude Code continúa versionado independientemente y no se republica con este release.

## Verificación requerida para publicar

- Bundle validation, suite completa, privacy scan, `compileall` y `git diff --check`.
- Lifecycle Codex real con gates en estado desechable: login personal, operación sintética read-only del core instalado, preservación por hash del workspace, retiro y limpieza de autenticación temporal.
- CI exitosa de rama/tag, readback remoto de rama/tag y readback del GitHub Release publicado.
