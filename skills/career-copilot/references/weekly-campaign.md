# Planeación semanal de campaña privada

[English](#english) · [Español](#español)

## English

Use this local report to decide what to do this week without treating waiting or a sent message as a result. Start with an existing private tracker CSV, a [company registry](target-companies.md), and a separate JSON activity file. The fictional JSON below shows the fields; omit categories you haven't recorded or leave them empty. An outcome marked `verified` needs a short evidence reference; drafts and attempts do not count as outcomes. No source is contacted, and the tracker, registry and activity input are not modified.

From the installed skill directory, set `WORKSPACE` to your existing private directory outside Git. Use Python 3.11 or later. [Run the command below](#ejecución) using the date you want as the first day of the review. With no `--output`, the report is shown in the terminal only. To keep a copy, choose a new private output filename; an existing report at that path can be replaced. Verify `actionable_items`, `passive_waiting` and `research_gaps` before planning any action. If an input is missing or invalid, fix it or use a private note with the same categories. Rerun the report after updating your inputs; it neither infers confirmed events nor computes conversions.

## Español

Genera una revisión de una semana. No aplica, envía, contacta ni cambia el tracker, el registro de empresas ni la entrada de actividad. Separa trabajo planeado, borradores, acciones autorizadas, intentos y resultados verificados.

## Entradas privadas

- `tracker.csv`: la revisión de vencidos usa la semántica neutral de `pipeline.py --review-tracker`.
- `targets.json`: el registro creado con `scripts/target_companies.py`.
- `weekly-context.json`: foco y registros explícitos de actividad.

Ejemplo de contexto:

```json
{
  "focus": ["Priorizar oportunidades Director con evidencia vigente"],
  "drafts": [{"id": "draft-1", "kind": "follow_up", "opportunity_id": "job-1", "status": "draft"}],
  "authorized_actions": [{"id": "auth-1", "kind": "research", "scope": "market signals", "authorized_at": "2026-09-07"}],
  "attempts": [{"id": "attempt-1", "action_id": "auth-1", "attempted_at": "2026-09-08", "result": "blocked"}],
  "outcomes": [{"id": "outcome-1", "subject": "job-1", "state": "verified", "evidence_ref": "evidence/gmail-evidence.jsonl#opaque-id"}],
  "learning": [{"observation": "Interviews clustered in cloud delivery", "interpretation": "candidate reflection", "next_experiment": "review case preparation"}]
}
```

Un `outcome` con estado `verified` requiere `evidence_ref`. `authorized_actions` no puede ser enviar, aplicar, contactar, publicar ni mutar un status.

## Ejecución

Desde el directorio instalado del skill, con Python 3.11 o posterior, asigna a `WORKSPACE` la ruta de tu carpeta privada existente, fuera de Git. Usa como `--week-start` el primer día de la revisión. El comando sin `--output` sólo muestra el reporte en la terminal; si quieres conservarlo, elige un archivo privado nuevo con `--output` porque un reporte anterior en esa ruta se puede reemplazar.

```bash
python3.11 -B scripts/weekly_campaign.py \
  --tracker "$WORKSPACE/tracker.csv" \
  --targets "$WORKSPACE/targets.json" \
  --context "$WORKSPACE/weekly-context.json" \
  --week-start 2026-09-07
```

El reporte separa:

- `activity`: acciones autorizadas e intentos; no impone cuota universal.
- `outputs`: borradores, no acciones enviadas.
- `outcomes`: únicamente lo que fue verificado y referenciado.
- `learning`: observación, interpretación y siguiente experimento del candidato.
- `actionable_items`: follow-ups vencidos derivados y próximos pasos de investigación explícitos.
- `passive_waiting`: procesos en espera sin crear trabajo artificial.
- `research_gaps`: frescura de evidencia de empresa y Human Path en relojes separados.

Los escenarios sintéticos de bajo y mayor volumen tienen la misma semántica; el volumen no crea metas ni fuerza cada oportunidad a recorrer todas las etapas.

Si falta una entrada o no es válida, corrígela o anota las mismas categorías en una nota privada. Vuelve a correr la revisión después de actualizar los datos. Ninguna salida autoriza por sí sola un contacto ni un cambio de estado.

Si ya llevas un historial explícito de hitos confirmados, puedes consultar por separado la [vista experimental de eventos confirmados](confirmed-events.md). `weekly_campaign.py` no lee ese historial, no deduce eventos del tracker y no calcula conversiones.
