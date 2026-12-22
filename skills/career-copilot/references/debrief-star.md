# Interview debrief → pending STAR evidence / Debrief → pendiente STAR

Use this optional local workflow when **a question asked of the candidate** exposed a gap in their own evidence. A question for the employer, sentiment, or an unanswered follow-up isn't a STAR gap. This does not change the interview result, vacancy tracker, CV, calendar, or anything external. Keep the inputs and output private; don't run with private text in a logged chat or synced folder.

**ES:** Úsalo cuando una pregunta **que te hicieron a ti** dejó al descubierto que no tenías un ejemplo defendible. No confundas eso con una pregunta que tú le hiciste a la empresa, una impresión o un seguimiento. El flujo no cambia el tracker, el resultado de la entrevista ni el CV, ni contacta a nadie. Mantén entradas y salidas en tu carpeta privada; no pegues textos en un chat con registro.

## 1. Record one question / Guardar una pregunta

In a private debrief JSON inside the workspace, in addition to its existing `outcome`, set `opportunity_id` (exact existing tracker ID), `round_id` (stable ID for the round), `interview_on` (`YYYY-MM-DD`, already occurred), and `star_gaps` (list of short candidate-selected questions). This is separate from `unanswered_questions`; the existing renderer can display both. Give the debrief file owner-only permissions (`0600`). Use a stable round ID even if its file moves; repeating the same opportunity, round, date and question does not create another item. No transcript or contact data is needed.

**ES:** Agrega los campos anteriores al JSON privado del debrief. Usa el ID exacto del tracker, un ID estable de ronda y sólo preguntas que tú confirmes. Revisa la propuesta antes de guardar. El pendiente copia únicamente la pregunta, fecha, ronda, oportunidad y referencia local, no el debrief completo.

From the skill directory with Python 3.11+, put a request such as `{"debrief":"notes/debrief.json","question":"¿Cómo resolviste un desacuerdo sobre prioridades?"}` into a private file. `debrief` is relative to the workspace and `question` is an exact `star_gaps` entry. In these snippets, `WORKSPACE` is the existing private directory, `REQUEST` an owner-only JSON file, and `APPROVED_PLAN` the exact plan you chose to approve:

```sh
python3.11 -B scripts/debrief_star.py record --workspace "$WORKSPACE" --lang es < "$REQUEST"
python3.11 -B scripts/debrief_star.py record --workspace "$WORKSPACE" --lang es --apply-sha256 "$APPROVED_PLAN" < "$REQUEST"
```

Without `--apply-sha256`, every record or resolution command is a preview and changes nothing. Repeat with the same request, exact workspace and returned `plan_sha256` **only after the candidate separately approves the exact change**. The identifier alone is not consent. If it no longer matches, inspect a new preview. If a host blocks a write, do not disable its approvals; use the documented private terminal flow instead.

## 2. Resume / Retomar en otra sesión

```sh
python3.11 -B scripts/debrief_star.py view --workspace "$WORKSPACE" --lang es --opportunity-id "$OPPORTUNITY_ID"
```

Use `--pending-id` instead to see one `gap-…` item. No source interview file or chat history is needed at resume. During future interview preparation, ask whether you want to revisit an open gap rather than assuming it is relevant to the new interview. No pending or closed question counts as a story.

## 3. Choose how to resolve it / Elige cómo resolverlo

- **`link`**: JSON with `pending_id` and `story_id`. Use an existing complete, candidate-confirmed story after checking it fits the question. Legacy evidence, incomplete, restricted, or unconfirmed records are not eligible. A link doesn't rewrite the story or grant disclosure. / Enlaza una historia existente confirmada que sí responda la pregunta; no modifica su contenido ni permite compartirla.
- **`draft`**: JSON with `pending_id` and `capture` (see below). Preview only; lists missing facts. An incomplete draft can leave `context`, `challenge`, `evidence_reference` empty and the lists empty. / Prepara un borrador no confirmado, sin guardarlo en el banco ni rellenar huecos.
- **`confirm-story`**: Same JSON as `draft`, but it must include a situation, challenge, at least one action, one observed result, and a short private evidence reference. The tool performs no independent factual verification. Run once to preview, then repeat with the exact approved plan after verifying the facts and unknowns. It appends one `candidate_private` story and links the pending item through that story's provenance. No numerical metrics are invented or required. / Confirma sólo hechos defendibles; deja sin cuantificar lo que no se midió. Revisa de nuevo antes de guardar; confirmar el pendiente no confirma una historia.
- **`close`**: JSON with `pending_id` and `reason` (short candidate-supplied text). Close without a story when no defensible example exists or this is not worth pursuing. / Cierra sin historia; no se agrega nada al banco.

Example `capture` (synthetic, replace the `pending_id` with the actual saved ID):

```json
{"pending_id":"gap-example","capture":{"title":"Dependencia compartida","context":"Dos equipos compartían una dependencia.","challenge":"Las fechas objetivo no podían coexistir.","actions":["Facilité una sesión para acordar prioridades."],"results":{"facts":["Los equipos acordaron un orden de entrega."],"unknowns":["No se midió el tiempo ahorrado."]},"evidence_reference":"Nota local de revisión de alcance"}}
```

```sh
python3.11 -B scripts/debrief_star.py draft --workspace "$WORKSPACE" --lang es < "$REQUEST"
python3.11 -B scripts/debrief_star.py confirm-story --workspace "$WORKSPACE" --lang es < "$REQUEST"
python3.11 -B scripts/debrief_star.py confirm-story --workspace "$WORKSPACE" --lang es --apply-sha256 "$APPROVED_PLAN" < "$REQUEST"
```

Use the same preview/apply pattern for `link` and `close`. Check `applied_verified`, then open the scoped `view` again. Pending records are in `debrief-star.json`; confirmed new stories use the existing `stories.jsonl`. Do not edit these files while an approval is pending or use a legacy writer concurrently. A missing linked story is reported as unavailable—no substitute is inferred. File permissions do not provide encryption. / Tras aplicar, vuelve a consultar el pendiente. No uses otro escritor simultáneamente. Si falta la historia enlazada, se informa sin inferir un reemplazo. Los permisos privados no cifran los datos.
