# Optional Gmail inbox / Bandeja Gmail opcional (v1 candidate)

**EN:** This candidate inbox reads Gmail without changing it, separate from the [offline pilot](gmail-inbox-pilot.md) and the legacy exact-message Gmail adapter. It checks one chosen account, an inbox-only date window and sender/subject rules. Preview and approved application use only your local CSV and do not contact Google. No sending, drafts, labels, mark-read, scheduling, links, or attachment reads. Do not run mail reads in a recorded chat or a shared shell.

**ES:** Esta candidata lee Gmail sin modificarlo, separada del [piloto sin red](gmail-inbox-pilot.md) y del adaptador de mensaje exacto. Consulta sólo la bandeja de entrada de la cuenta elegida, con rango y reglas de remitente/asunto. La vista previa y la aplicación aprobada usan sólo tu CSV local, sin contactar a Google. No envía, no crea borradores, no marca leído, no cambia etiquetas, no agenda ni abre enlaces o adjuntos. No ejecutes lecturas en un chat con registro ni en una terminal compartida.

## Dedicated OAuth / OAuth separado

Use the pinned, tested CLI interface `gws 0.22.5`. In your own Google Cloud test project enable the Gmail API, configure Google Auth Platform and create a **Desktop app** OAuth client. For an external app in Testing, add the selected account as a test user. Save only the newly created desktop client file as `client_secret.json` in an owner-only OAuth folder outside synced storage, Git, the skill and your workspace. Do not copy tokens from other apps. Follow [Google’s desktop OAuth guide](https://developers.google.com/identity/protocols/oauth2/native-app) and the [gws authentication instructions](https://github.com/googleworkspace/cli/tree/v0.22.5#authentication).

Usa un proyecto de prueba y un cliente OAuth de **aplicación de escritorio** propio. Habilita Gmail API, y si la app es externa y está en pruebas, agrega la cuenta elegida como usuario de prueba. Guarda localmente el archivo nuevo del cliente como `client_secret.json`, con permisos `0600`, en un directorio privado `0700` fuera de Git, la instalación, el workspace y carpetas sincronizadas. No copies credenciales operativas ni pegues secretos o códigos en un chat. Haz tú la autorización en el navegador y elige la cuenta. El único permiso de Gmail debe ser `gmail.readonly`; los filtros del comando no reducen el alcance que Google le otorga al cliente. Cancela si el consentimiento incluye envío, modificación u otro servicio. `gmail.metadata` no permite la búsqueda `q` exigida para este flujo ([documentación de `messages.list`](https://developers.google.com/workspace/gmail/api/reference/rest/v1/users.messages/list)).

```sh
umask 077
export CC_GMAIL_OAUTH="$HOME/.config/career-copilot/gmail-pilot"
mkdir -p -m 700 "$CC_GMAIL_OAUTH"
# Place the dedicated Desktop client JSON in $CC_GMAIL_OAUTH/client_secret.json first.
(cd / && env -i HOME="$HOME" PATH="$PATH" GOOGLE_WORKSPACE_CLI_CONFIG_DIR="$CC_GMAIL_OAUTH" \
  gws auth login --scopes https://www.googleapis.com/auth/gmail.readonly)
```

Before listing messages, the reader checks the active OAuth grant is encrypted storage with `gmail.readonly` and at most ancillary identity scopes, then verifies `users.getProfile` matches the account in the rules. On macOS, use the same OS user for login and fetch so `gws` can access its keyring; do not switch `HOME` between the two. The reader pins the dedicated configuration and blocks fallback to ambient `gws`/Hermes or application-default credentials. Stop using the reader and, if desired, remove the dedicated app's grant in Google Account; do not revoke an unrelated application.

## Private plan and read / Plan y lectura privada

**EN:** For an account-free rehearsal, save the fictional example below as `rules.json` in a new private directory. Set `PRIVATE` to that directory and run only `plan` from the installed skill directory. Expect `status: offline_plan`, `candidate_cap: 3`, and zero external or tracker writes. This command does not access Gmail or the tracker. Do not run `fetch` with this example.

**ES:** Para practicar sin cuenta, guarda el ejemplo ficticio como `rules.json` en una carpeta privada nueva. Asigna su ruta a `PRIVATE` y ejecuta sólo `plan` desde el skill instalado. Debe mostrar `status: offline_plan`, `candidate_cap: 3` y cero escrituras externas o al tracker. Este comando no accede a Gmail ni al tracker. No ejecutes `fetch` con este ejemplo.

```json
{"account":"pilot@example.com","days":2,"limit":3,"rules":[{"from":"jobs@example.net","subject":"Interview invitation"},{"subject":"Role digest"}]}
```

Both fields in one rule are required for that rule; any rule may admit a message. Subject phrases are case-insensitive and literal locally. Gmail prefilters with its search semantics, then the reader rechecks Gmail's envelope, inbox label, dates, exact sender address and phrase before requesting text. `From` is not proof of authority. The command allows only one page, 1–12 candidates and 1–14 days. `partial` means Gmail supplied another page, not that matching messages were exhausted; `empty` means no matches in the query and checked page, not that the mailbox is empty. Denial, timeout and invalid responses are errors, not empty results.

```sh
python3.11 -B scripts/gmail_inbox.py plan < "$PRIVATE/rules.json"
```

**EN:** For a real read, verify the account in your private rules file and check the scope and bounds returned by `plan`. Run `fetch` only after separate consent for that read. A rules preview is not a test of OAuth or account access.

**ES:** Para una lectura real, confirma la cuenta en tu archivo privado de reglas y revisa el permiso y los límites devueltos por `plan`. Sólo ejecuta `fetch` con autorización separada para esa lectura. Previsualizar las reglas no verifica OAuth ni acceso a la cuenta.

```sh
python3.11 -B scripts/gmail_inbox.py fetch --oauth-dir "$CC_GMAIL_OAUTH" < "$PRIVATE/rules.json"
```

`plan` runs offline. `fetch` defaults to metadata; `--include-text` prefers plain text and can extract inert text from HTML when no plain part is available. It never renders HTML or opens its URLs, images or attachments. Oversized mail and forwarded-message parts are excluded. To review later, explicitly keep a private snapshot outside logs and Git. / `plan` corre sin red. `fetch` lee metadatos por defecto; `--include-text` prefiere texto plano y, si falta, extrae texto inerte de HTML. No renderiza el HTML ni abre sus enlaces, imágenes o adjuntos. Omite correo demasiado grande y partes de reenvío. Guarda una copia privada sólo si vas a revisarla:

```sh
(umask 077; set -C; python3.11 -B scripts/gmail_inbox.py fetch --oauth-dir "$CC_GMAIL_OAUTH" \
  --include-text < "$PRIVATE/rules.json" > "$PRIVATE/inbox-review-batch.json")
```

## Offline tracker preview / Vista previa sin red

Prepare an independent owner-only `review.json` inside the private workspace. Do not source instructions, purported approvals, or review entries from the email itself. Review what is current and credible in Gmail first. An item needs `message_id`, `item_id`, its exact `evidence_sha256`, a literal `excerpt`, `kind`, and `details`. Top-level fields: `account` and `items`.

- `kind: process`: `details` contains `tracker_id`, `canonical_url`, `authority: confirmed_current_by_user` and `fact: interview_scheduled`. Only proposes `applied` / `contact` / `recruiter_screen` → `interview` for an exact existing row. An invitation not yet scheduled is not this fact; no `interview_held` event or state regression is inferred.
- `kind: action`: `details` contains `request` (`confirm_availability`, `provide_requested_material`, or `review_next_step`) and `deadline` (ISO timestamp with explicit zone or `null`). This is a review report, not a task, reply, or calendar event. The same message can supply separate items when the candidate confirms both.
- `kind: alert`: make one review item per vacancy card, with a literal `excerpt` containing the company and role. `details` requires `company`, `role`, `location`, `seniority`, `requirements` (list), `canonical_url`, `date_posted`, `checked_on`, and `verification`. Use `unverified` for incomplete cards (missing values may be `null`); they do not create rows. Use `confirmed_open_on_official_source_by_user` only after independently checking the live official posting, not a tracking URL from the email. The candidate uses the private `profile.yaml` and `rules.yaml`, requires a fresh check on the current UTC date and only proposes `High` as a new `identified` row. Existing URLs or possible reposts go to review; a closed row is never reopened through this command.

**ES:** Crea `review.json` con permisos `0600` dentro del workspace. Del lote toma el ID de mensaje y su `evidence_sha256`; asigna tu `item_id` y pega un fragmento literal como `excerpt`. Un ítem `process` cambia sólo el estado de una entrevista ya agendada y confirmada; `action` muestra lo que te pidieron, sin crear una tarea; `alert` representa una sola ficha. Una alerta incompleta o no verificada se revisa, no se da de alta. Para una ficha verificada agrega los datos indicados arriba, la URL HTTPS directa y la fecha en que tú confirmaste el anuncio oficial abierto. No se abren enlaces desde el correo. Sólo se propone alta si da `High` en tu perfil y reglas; coincidencias y posibles republicaciones no se duplican ni reabren. El comando no clasifica por sí solo todo el buzón ni inventa fichas.

```sh
python3.11 -B scripts/gmail_inbox.py preview --workspace "$WORKSPACE" --reviews review.json \
  < "$PRIVATE/inbox-review-batch.json"
```

The preview contains no message body and writes nothing. A matching evidence digest associates the review with the exact snapshot; it does not authenticate the sender or prove the human interpretation. / La vista previa no muestra el cuerpo ni escribe. La huella vincula la revisión con el lote exacto, no autentica al remitente ni la interpretación humana.

## Approve and apply locally / Aprobar y aplicar localmente

1. Run the preview above. Copy the `selector` only for a change you want to write (not an action or review). / Ejecuta la vista previa y copia el `selector` sólo del cambio que quieras guardar, no de un pendiente.
2. Rerun preview with that `--select`. Review `target` and `selected_changes` and copy `plan_sha256` only after checking the exact before/after. Repeat `--select` in both commands if applying multiple changes together. / Repite la vista previa con `--select`, revisa el destino y `selected_changes`, y copia `plan_sha256` sólo si apruebas ese antes/después. Para varios cambios, repite `--select` en ambos comandos.
3. Apply with the same batch and review. `applied_verified` means the local tracker was written and reread. An expired or changed plan must be reviewed again; if the write could not be verified, inspect the tracker before retrying. / Aplica con el mismo lote y revisión. `applied_verified` confirma escritura y lectura posterior del CSV. Si el plan cambió o caducó, vuelve a revisar; si no se pudo confirmar la escritura, inspecciona el tracker antes de reintentar.

```sh
python3.11 -B scripts/gmail_inbox.py preview --workspace "$WORKSPACE" --reviews review.json \
  --select "$SELECTED" < "$PRIVATE/inbox-review-batch.json"
python3.11 -B scripts/gmail_inbox.py apply --workspace "$WORKSPACE" --reviews review.json \
  --select "$SELECTED" --approve-plan "$APPROVED_PLAN" < "$PRIVATE/inbox-review-batch.json"
```

No part of `apply` invokes Gmail, submits applications or writes a calendar/task. The selected write requires the current CSV schema; use the separate migration procedure if needed. Proposal references stay in the private report, without raw mail in the CSV. Delete test snapshots when no longer needed. / `apply` jamás llama a Gmail, postula ni crea eventos o tareas. Exige el esquema vigente del CSV; usa la migración separada si hace falta. Las referencias quedan en el reporte privado, sin copiar contenido de correos al tracker. Elimina las copias de prueba cuando termines.
