# Career Copilot 0.19.0 — Release de preparación para directorio Marketplace de Claude Code

English version: [docs/ROADMAP-0.19.0.md](../ROADMAP-0.19.0.md).

## Alcance del release

`v0.19.0` prepara una distribución reproducible para Claude Code desde el único núcleo canónico en `skills/career-copilot/`.

- El builder del marketplace Claude lee la versión del manifiesto portable canónico, evitando que el plugin generado lleve silenciosamente un número de release obsoleto.
- El builder continúa copiando y verificando por SHA-256 el núcleo canónico y rechaza enlaces y rutas de estado privado/runtime.
- El paquete documentado sigue siendo sólo-skill: no se agregan hooks, servidor MCP, tools, telemetría, credenciales, esquema de configuración, dependencias, servicio, cron ni red durante la instalación.
- La procedencia de cualquier artifacto de distribución externo debe identificar el tag upstream validado y el commit completo exacto; los artifactos generados no son una segunda autoridad de implementación.

## Límite de evidencia

El lifecycle desechable de Claude Code permanece verificado localmente: validar, agregar marketplace, instalar, descubrir, ejecutar la operación sintética desde el núcleo instalado, deshabilitar, desinstalar, retirar y preservar un workspace privado externo sintético.

Esta evidencia prueba sólo el lifecycle local evaluado. **No** establece envío, admisión, búsqueda, revisión, listado oficial, instalación alojada ni endorsement del proveedor en el directorio de Anthropic.

## Invariantes de seguridad conservados

- Los workspaces de candidato permanecen explícitos, privados y externos al checkout, artifacto de marketplace y repositorios Git.
- `draft_only` sigue siendo el valor predeterminado; ningún paso de distribución contacta, postula, publica, autentica ni muta un pipeline real de candidatos.
- La publicación a cualquier directorio externo es una acción independiente que requiere autorización y lectura posterior antes de afirmarse.

## Verificación del release

```bash
python3 scripts/validate_bundle.py
python3 -m unittest discover -s tests -v
python3 skills/career-copilot/scripts/privacy_scan.py .
python3 scripts/claude_lifecycle.py
python3 -m compileall -q scripts contracts tests skills/career-copilot/scripts
git diff --check
```
