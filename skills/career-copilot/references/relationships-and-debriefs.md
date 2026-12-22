# Relationship intelligence and interview debriefs

[Meeting and debrief examples](#informational-meeting-preparation) · [Español](#español)

## Private relationship artifact

Store candidate-owned relationship records in the private workspace, never in the skill, installed profile or a Git repository. A record separates:

- `relationship_role`: contact, advocate, connector, recruiter/poster, probable decision maker or confirmed decision maker;
- `influence` and `strength`;
- `current_company` and `current_role`;
- `evidence`, direct `source_url`, `confidence` and `freshness`;
- `authorization.contact`, `reference`, `referral`, `follow_up` and `introduce`.

Identity, influence and authorization are independent. Discovering or confirming a person never authorizes contact, reference use, referral language, an introduction or follow-up. Legacy confirmed `trusted_contact` records are conservatively mapped as authorized contacts only for backward compatibility; new records must state authorization explicitly.

Probable and confirmed decision makers remain distinct. A probable identity without direct confirmation stays in `unverified_paths`.

## Selective weak-tie reconnection

This route is for building or renewing a professional relationship, **not** for outreach about a specific vacancy. Read the candidate's private `rules.yaml` `relationship_networking` settings before proposing work. If enabled, propose at most `max_candidates_per_cycle` candidates (default: 3; fewer or zero is valid).

Each candidate must have a real, candidate-owned relationship context such as a former colleague, client, industry contact or indirect connection with an explicit shared context. For every proposed reconnection, keep private:

- the verified relationship context and its freshness;
- the distinct perspective, industry or non-redundant network bridge it could provide; and
- an optional short, personal draft.

The first-contact draft must not ask for a job, a specific vacancy, a referral or an introduction. It may renew the connection, share a truthful relevant update, or invite a low-pressure exchange. The configured prohibitions in `initial_contact` are hard limits. A draft remains a draft; exact contact authorization and the configured external-action mode still govern any sending.

For a specific vacancy, do **not** relabel this route as relationship building to bypass the Human Path workflow. Follow the normal vacancy workflow, preserve the distinction between discovery and authorization, and use vacancy-specific outreach only with the required current evidence and exact approval.

## Evidence-led positioning

For a pitch, introduction or letter, select two or three private, verified proof points. Each proof point should make clear:

1. the problem or scope (scale, complexity, region, portfolio or relevant stakeholder);
2. the candidate's leadership action; and
3. a concrete outcome, only when supported by the candidate profile, approved CV or a confirmed story record.

Prefer evidence relevant to the opportunity. Do not invent numbers, certifications, technical depth, outcomes or relationship claims. The process may prepare candidate-review-only wording, but it never modifies a source CV without explicit, fresh candidate approval.

## Informational meeting preparation

Start with a known relationship or a confirmed meeting. Use Python 3.11 or later from the installed skill directory to preview this fictional brief. The preview is JSON with a `markdown` field; it writes no file. For your own brief, use a private relationship JSON instead. A separate meeting file can be supplied with `--meeting` if you don't embed it.

```bash
python3.11 -B scripts/pipeline.py --relationship-prep examples/synthetic/relationship-meeting.json
```

The meeting object can instead be embedded as `meeting` in the relationship artifact. It may include company, topic, objective, timebox, context, questions, a draft follow-up and a structured outcome. The output:

- labels each relationship and its authorization state;
- records objectives, questions and supplied outcomes;
- never claims a commitment or referral unless explicitly present;
- leaves follow-up as a draft;
- never sends, contacts or updates the application tracker.

If you choose to save it with `--relationship-prep-md`, inspect the destination first and use a new file in a dedicated private folder. The writer can replace an existing target and sets its parent directory to `0700`. The brief is read back at `0600` and writes inside the distribution, installed profile or Git are rejected. If the file is rejected, keep a manual private note with the same questions and try again only after correcting the input or destination.

## Post-interview debrief

Allowed outcomes are:

- `positive`
- `ambiguous`
- `rejected`
- `no_response`
- `failed_interview`

Run:

```bash
python3.11 -B scripts/pipeline.py --interview-debrief examples/synthetic/interview-debrief.json
```

Keep `observed_facts` separate from `candidate_interpretation`. Sentiment is reflective context only and never changes tracker state. Record preparation, logistics, story quality, questions, signals, close, improvements, learning and unanswered questions without rewriting prior history.

This preview prints JSON only. For a real debrief, pass your private JSON and review what was observed and what was not decided. If you also pass `--interview-debrief-md`, the same private-path and replacement rules apply. If a result is uncertain, use `ambiguous` instead of declaring a rejection; use `no_response` for explicitly observed silence, not to infer closure.

`learning` can inform future private briefs. It is not evidence about an employer and must not retroactively alter prior interview records or tracker rows.

The optional [debrief → pending STAR workflow](debrief-star.md) is separate from rendering a debrief. A candidate-selected `star_gaps` item is a question asked of the candidate that lacks evidence, not an unanswered question for the employer. Save it only after a separate preview approval. No story is added until an exact new story gets its own confirmation.

Rejected and failed-interview outcomes may produce respectful closure drafts. Other outcomes may also contain an appropriate draft. All remain drafts until an exact external action is separately approved, executed and verified; this CLI performs no external action.

## Synthetic verification

- `examples/synthetic/relationship-meeting.json`
- `examples/synthetic/interview-debrief.json`

These fixtures use synthetic identities and no live candidate data.

## Español

- **Antes de una reunión informativa:** parte de una relación que conozcas o una reunión confirmada. Revisa identidad, fuente y fecha, influencia y permisos por separado. Escribe objetivo, tiempo y preguntas; por ejemplo, «¿cómo se toman decisiones?» en vez de atribuir un compromiso. Desde el skill instalado, usa Python 3.11 o posterior y ejecuta el [ejemplo de reunión](#informational-meeting-preparation). Sustituye el ejemplo por tu JSON privado; la reunión puede venir dentro de `meeting` o en un archivo aparte con `--meeting`. El Markdown dentro del JSON debe distinguir preguntas, datos aportados y un seguimiento que sigue siendo borrador. Identificar a alguien no autoriza un contacto, referencia, referido, presentación ni seguimiento.
- **Después de una entrevista:** usa el [ejemplo de debrief](#post-interview-debrief) y luego tu JSON privado. Separa `observed_facts` (hechos) y `candidate_interpretation` (impresiones); un resultado incierto es `ambiguous`. El silencio, `no_response`, no equivale a rechazo ni cierre. Revisa preguntas abiertas, siguiente paso y aprendizajes sin cambiar el tracker ni reescribir el historial. Una pregunta **que te hicieron** y a la que le faltó evidencia puede guardarse como [pendiente STAR](debrief-star.md) sólo con otra vista previa y aprobación; no agrega una historia confirmada.
- **Privacidad y recuperación:** ambas vistas imprimen JSON. Para guardar Markdown, `--relationship-prep-md` y `--interview-debrief-md` requieren una ruta elegida por ti. Usa un archivo nuevo en una carpeta privada dedicada fuera de Git y de la instalación: el comando puede reemplazar el archivo y ajusta la carpeta contenedora a `0700` y el archivo a `0600`. Si falla, corrige la entrada o el destino sin reducir permisos, o usa una nota privada con las mismas secciones. El comando no envía, agenda ni cambia el tracker.
- **Relaciones sin vacante:** si activaste el reencuentro profesional en tus reglas, conserva tu vínculo verificable y usa únicamente un borrador para renovar el contacto; no pidas una vacante, referido ni presentación en ese primer acercamiento. Para una oportunidad específica usa [Human Path](human-path-and-interviewer-research.md) y revisa la autorización exacta por separado. Redacta mensajes sólo con evidencia propia que puedas respaldar, sin inventar logros ni tocar el CV de origen.
