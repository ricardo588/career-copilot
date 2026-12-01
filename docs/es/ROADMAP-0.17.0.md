# Career Copilot 0.17.0 — Release acumulativo multi-host

English version: [docs/ROADMAP-0.17.0.md](../ROADMAP-0.17.0.md).

## Alcance del release

Este release acumulativo consolida la base del paquete portable de Marketplace con el trabajo de portabilidad multi-host terminado después de `v0.16.0`.

- Agrega el contrato de hosts versionado y la matriz offline de capacidades para catorce hosts de agentes.
- Verifica ciclos locales completos y desechables para **Hermes Agent**, **Claude Code** y **OpenClaw**: instalación, descubrimiento por el host, operación sintética desde el núcleo instalado y retiro, preservando un workspace privado externo sintético.
- Conserva un único núcleo portable canónico en `skills/career-copilot/`; los adaptadores y builders empaquetan o copian ese núcleo sin bifurcar sus flujos.
- Corrige la metadata portable de Hermes para que el loader real descubra exactamente un skill `career-copilot` y cero diagnósticos.
- Agrega cobertura de conformance, loader real, builder de marketplace Claude y verificación de lifecycle.

## Límite confirmado de hosts

| Host | Estado | Ruta local de distribución |
|---|---|---|
| Hermes Agent | `executable_verified` | Paquete portable Agent Plugins v1 mediante lifecycle local aislado `file://`. |
| Claude Code | `executable_verified` | Marketplace local sólo-skill, generado y verificado por hashes. |
| OpenClaw | `executable_verified` | Source canónico instalado en un root gestionado configurado y aislado. |

El CLI OpenClaw `2026.5.18` instalado no interpreta el formato más nuevo `openclaw skills install ./path`. La ruta verificada para OpenClaw es su root de estado gestionado `skills/`; no es una afirmación de publicación ni admisión en ClawHub.

Las demás entradas de la matriz mantienen las clasificaciones documentadas de pendiente, adaptador requerido, sólo guía o no priorizado. La legibilidad de Markdown nunca basta como soporte ejecutable.

## Invariantes de seguridad conservados

- El único núcleo distribuible no contiene datos de candidatos, credenciales, estado de perfil, estado de runtime, telemetría, hooks, servidores MCP, servicios, cron ni comportamiento de red en la instalación.
- Los workspaces de candidato permanecen explícitos, privados y externos al checkout, a la distribución y a repositorios Git.
- `draft_only` sigue siendo el valor predeterminado; instalación, descubrimiento, habilitación y verificación sintética no autentican, contactan, postulan, publican, mutan un pipeline real ni ejecutan red.
- Cada lifecycle opera en estado de host desechable y comprueba que el retiro preserve el workspace externo sintético.

## Verificación del release

Los gates locales de release se completaron contra el candidato:

```bash
python3 scripts/validate_bundle.py
python3 -m unittest discover -s tests -v
python3 skills/career-copilot/scripts/privacy_scan.py
python3 skills/career-copilot/scripts/run_synthetic_demo.py --output-dir <temporary-directory>
python3 scripts/hermes_lifecycle.py
python3 scripts/claude_lifecycle.py
python3 scripts/openclaw_lifecycle.py
hermes plugins doctor . --ci
python3 -m compileall -q scripts contracts tests skills/career-copilot/scripts
git diff --check
```

## No afirmaciones explícitas

`v0.17.0` **no** publica a ClawHub, envía ni admite una entrada de catálogo Hermes, configura un modelo/proveedor/canal/gateway, crea un workspace de usuario, instala un runtime de host ni ejecuta una acción externa hacia candidatos. El tag y GitHub Release son publicación del repositorio; cada acción de marketplace o catálogo externo exige autorización y verificación separadas.
