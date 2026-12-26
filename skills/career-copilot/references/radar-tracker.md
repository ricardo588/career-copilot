# Radar in the local tracker / Radar en el tracker local

## English

Radar stores potential and verified opportunities in the **same private `tracker.csv`** created by bootstrap. It consumes supplied public-source observations; it does not search the web, fetch links, infer geography, independently authenticate the source, or track applications and interviews automatically. Use only after establishing the evidence in the relevant source yourself. It does not read or synchronize a Google Sheet, the Hunter tracker, or any other connector.

`view --filter all|potential|verified|in_process` is read-only. `potential` includes unverified, inaccessible and stale previously open vacancies. `verified` means open with supplied official evidence from the past 14 calendar days (inclusive), not necessarily eligible. `--country MX` reports `eligible`, `ineligible` or `unknown` from explicitly observed countries only. `in_process` uses the existing process stage independently. Explicit closure goes in `all` and, when appropriate, `in_process`; a block/404 without explicit closure is `inaccessible`, not closed. The latest check and the preceding authoritative confirmation remain separate. `--as-of` is for evaluating freshness, not reconstructing a historical snapshot.

`record` accepts one JSON observation on stdin. See the [first discovery](../examples/synthetic/radar-potential.json) and [promotion of the same discovery](../examples/synthetic/radar-verified.json). Only pass public, stable job and post links; omit session URLs, signed parameters, tokens, contact information, private page contents and application forms. Do not convert detection or update dates to publication dates. The employer-specific issuer (e.g. `greenhouse/company-board`) and exact requisition belong to the official confirmation, not to an aggregator's claim. You can supply a single sighting at a time; a linked alias is recognized against an existing confirmed official URL. When supplying multiple sightings together, each alias must explicitly link to that exact verified URL. Title and bare requisition number do not merge records. Query/fragment changes are not silently normalized. If existing rows or evidence conflict, the command refuses to merge or overwrite any row.

Preview is the default. Pass the same input and `--apply-sha256` from the preview only for the exact local change approved by the candidate. The first authorized write can append `radar_evidence` to supported CSV schemas; it preserves historical IDs and process data and does not convert legacy review dates into proof of availability. A new discovery has no process stage until explicitly evaluated or tracked. Only an open, fresh Radar canonical vacancy can have evaluation recorded through the existing pipeline; it updates the same ID. Passing the alias to pipeline tracking does not create a second row.

## Español

El Radar conserva hallazgos y vacantes verificadas en **el mismo `tracker.csv` privado** que crea el arranque del skill. Lee observaciones suministradas: no busca, no visita enlaces, no comprueba por sí mismo la autoridad del origen ni registra postulaciones o entrevistas. No conecta Sheets ni el tracker de Hunter. Las vistas no escriben y no generan un histórico paralelo.

- `potential`: sin verificar, inaccesible o con verificación de vigencia desactualizada. `verified`: ficha abierta con evidencia oficial aportada dentro de los últimos 14 días naturales, incluido el día 14. Estar vigente no implica elegibilidad. `--country MX` compara únicamente con los países explícitos de la evidencia; si no constan, devuelve `unknown`.
- `in_process`: usa la etapa ya registrada, independiente de la vigencia. Un cierre explícito no cancela una entrevista; un bloqueo/404 no confirma cierre. La vista `all` incluye cierres y hallazgos. La vista no reconstruye el pasado si se usa una fecha anterior a las observaciones.
- `record`: lee una observación JSON por stdin; no incluyas credenciales, enlaces firmados/de sesión, información de contacto ni texto privado. Usa el nombre del empleador y del portal/espacio emisor, con el ID que publicó la fuente oficial. No fusiones por título, país inferido o número alegado. Mantén la fecha de detección separada y deja la publicación vacía si no consta. La equivalencia de enlaces requiere un vínculo observado a la ficha exacta. Si se disputan dos filas existentes, la operación se bloquea sin escribir.
- Vista previa por defecto. La escritura local del plan requiere aprobación explícita y `--apply-sha256` del plan exacto, con la misma entrada. Al actualizar el esquema compatible en la primera escritura, conserva los IDs, la etapa y los datos de seguimiento. El Radar no cambia etapa, siguiente acción, contactos ni recomendación.

## Disposable smoke / Ejemplo desechable

**English.** Try this when you want to save a lead before you can verify the official vacancy. The fixtures are fictional: do not open their links or run this in your real tracker. Set `SKILL_DIR` to the installed skill directory and `WORKSPACE` to a new empty folder outside the installation and Git. Use `python3.11` or another interpreter you verified runs Python 3.11 or later. The date below matches the fixtures; for your own recent evidence use the date on which you are evaluating freshness. See [automatic search](radar-search.md) for a separate opt-in public read.

**Español.** Usa este ejemplo para practicar cómo guardar un hallazgo antes de verificar la vacante oficial. Los datos son ficticios: no abras sus enlaces ni uses tu tracker real. Asigna a `SKILL_DIR` la ruta del skill instalado y a `WORKSPACE` una carpeta nueva y vacía fuera de la instalación y de Git. Usa `python3.11` o un intérprete que hayas comprobado que ejecuta Python 3.11 o posterior. La fecha corresponde al ejemplo; para tus propios datos usa la fecha en que estás evaluando la vigencia. La [búsqueda automática](radar-search.md) es una consulta pública separada y opcional.

```bash
RADAR="$SKILL_DIR/scripts/radar_tracker.py"
LEAD="$SKILL_DIR/examples/synthetic/radar-potential.json"
OFFICIAL="$SKILL_DIR/examples/synthetic/radar-verified.json"
RADAR_DAY=2026-12-09
python3.11 "$SKILL_DIR/scripts/bootstrap_workspace.py" --workspace "$WORKSPACE"
python3.11 "$RADAR" --workspace "$WORKSPACE" --as-of "$RADAR_DAY" record < "$LEAD"
```

**English.** The first `record` shows a plan (`applied: false`). Review the intended row and, only if you want to save it, set `LEAD_PLAN` to its `plan_sha256` before running the next block. `verified_readback: true` confirms the local save, not that the lead is official. The potential view should show one `unverified` row. The last command previews the official evidence without writing.

**Español.** El primer `record` muestra un plan (`applied: false`). Revisa la fila propuesta y, sólo si quieres guardarla, asigna su `plan_sha256` a `LEAD_PLAN` antes de continuar. `verified_readback: true` confirma el guardado local, no que la vacante sea oficial. La vista de hallazgos debe mostrar una fila `unverified`. El último comando previsualiza la evidencia oficial sin escribir.

```bash
python3.11 "$RADAR" --workspace "$WORKSPACE" --as-of "$RADAR_DAY" record --apply-sha256 "$LEAD_PLAN" < "$LEAD"
python3.11 "$RADAR" --workspace "$WORKSPACE" --as-of "$RADAR_DAY" view --filter potential --country MX
python3.11 "$RADAR" --workspace "$WORKSPACE" --as-of "$RADAR_DAY" record < "$OFFICIAL"
```

**English.** If the official evidence matches the same vacancy and you approve the update, set `OFFICIAL_PLAN` to the second plan's `plan_sha256`. Expect one verified and eligible row with both links, the same local ID, and no process stage or publication date. If the tracker or evidence changed after either preview, inspect a new plan rather than applying an obsolete one. Keep real JSON output private. See the [CSV schema](tracker-schema.md).

**Español.** Si la evidencia oficial corresponde a la misma vacante y apruebas actualizarla, asigna a `OFFICIAL_PLAN` el `plan_sha256` del segundo plan. Debe quedar una sola fila verificada y elegible, con ambos enlaces, el mismo ID local y sin etapa ni fecha de publicación. Si el tracker o la evidencia cambió desde una vista previa, revisa un plan nuevo en vez de aplicar el anterior. Conserva en privado la salida JSON real. Consulta el [esquema CSV](tracker-schema.md).

```bash
python3.11 "$RADAR" --workspace "$WORKSPACE" --as-of "$RADAR_DAY" record --apply-sha256 "$OFFICIAL_PLAN" < "$OFFICIAL"
python3.11 "$RADAR" --workspace "$WORKSPACE" --as-of "$RADAR_DAY" view --filter verified --country MX
```
