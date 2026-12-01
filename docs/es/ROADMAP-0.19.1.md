# Career Copilot 0.19.1 — release inmutable de documentación multi-host

English version: [docs/ROADMAP-0.19.1.md](../ROADMAP-0.19.1.md).

`v0.19.1` convierte la guía de instalación multi-host verificada y ya publicada en `main` en un release versionado e inmutable. Es un release de documentación y procedencia de distribución: no cambia el comportamiento operativo del skill portable, su límite de privacidad ni su política de acciones externas.

## Incluye

- README y resumen de instalación bilingües centrados en el núcleo portable canónico, no sólo en Hermes.
- Rutas concretas de instalación, actualización y retiro para Hermes Agent, Claude Code y OpenClaw.
- Una guía dedicada de instalación Hermes; las instrucciones de perfil existentes se conservan en `docs/HERMES.md` y su contraparte en español.
- Documentación de Claude Code que apunta al marketplace hospedado en Git y lo distingue de la admisión al Directorio de Anthropic.
- Documentación OpenClaw para la ruta verificada del workspace de un agente configurado (`workspace/skills/career-copilot`), incluidos comandos de inspección explícitos con `--agent`.
- Política clara de distribución Apache-2.0: ClawHub queda excluido porque su licencia de formato de skill es `MIT-0` y no puede preservar el requisito Apache-2.0 de Career Copilot.
- Cobertura del validador para las nuevas guías Hermes bilingües y metadata de versión consistente entre `plugin.json`, `distribution.yaml` y `SKILL.md`.

## No-cambios deliberados

- No se agregaron hooks, MCP, tools, servicios, jobs cron, credenciales, telemetría, configuración de proveedor, comportamiento de red ni acciones externas automáticas.
- `draft_only` sigue siendo el valor predeterminado. Los workspaces de candidato siguen siendo elegidos por la persona, privados y externos a paquetes y repositorios Git.
- Este release no afirma merge al catálogo Hermes, admisión al Directorio de Anthropic ni disponibilidad en ClawHub.
- El artifacto de Claude Code se libera por separado como `v1.0.2`, con procedencia fijada a este tag y a su commit exacto.

## Verificación requerida para publicar

- Validación de bundle y suite completa de pruebas unitarias.
- Privacy scan y demo sintética con cero acciones externas y sin adquisición de red ejecutada.
- Validación de marketplace Claude y lifecycle desechable.
- Lifecycle de skill gestionado OpenClaw más comprobación de descubrimiento de workspace con agente configurado.
- Auditoría de enlaces Markdown relativos, `git diff --check`, CI exitoso de rama/tag y readback remoto del tag/release inmutable.
