# Career Copilot 0.18.0 — Release de compatibilidad de ruta de skill para Hermes

English version: [docs/ROADMAP-0.18.0.md](../ROADMAP-0.18.0.md).

## Alcance del release

`v0.18.0` elimina el placeholder de shell `${HERMES_SKILL_DIR}` no resuelto de los comandos locales documentados del núcleo portable. Los comandos usan ahora las rutas relativas `scripts/...` empaquetadas con el skill canónico, sin depender de una variable de entorno inyectada por el host que no estaba declarada.

- El núcleo canónico sigue siendo `skills/career-copilot/`; no se agrega un árbol alterno de flujos.
- El paquete, descriptor de distribución y frontmatter del skill declaran consistentemente `0.18.0`.
- La validación de release ahora comprueba que el manifiesto portable, descriptor de distribución y frontmatter del skill coincidan en una sola versión semántica, en vez de incrustar un número de release obsoleto en las pruebas.
- Las notas históricas 0.16.0 y 0.17.0 conservan sus rutas y enlaces cruzados originales.

## Invariantes de seguridad conservados

- Los workspaces de candidato permanecen explícitos, privados y externos al repositorio y al skill distribuido.
- `draft_only` sigue siendo el valor predeterminado. Ningún comando de este release autentica, contacta, postula, publica ni muta un pipeline real de candidatos.
- La distribución sigue siendo sólo-skill: no se añaden credenciales, telemetría, hooks, servidor MCP, servicio, cron, red durante instalación ni runtime de host.

## Verificación del release

```bash
python3 scripts/validate_bundle.py
python3 -m unittest discover -s tests -v
python3 skills/career-copilot/scripts/privacy_scan.py .
python3 skills/career-copilot/scripts/run_synthetic_demo.py --output-dir <temporary-directory>
hermes plugins doctor . --ci
python3 -m compileall -q scripts contracts tests skills/career-copilot/scripts
git diff --check
```

## No afirmaciones explícitas

`v0.18.0` no publica a ClawHub, admite una entrada de catálogo Hermes, crea un workspace, instala un runtime de host, configura un proveedor ni realiza una acción externa hacia candidatos. Un tag y GitHub Release son solamente publicación del repositorio; cada acción externa de directorio o catálogo exige autorización y verificación separadas.
