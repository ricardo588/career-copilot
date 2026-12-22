# CV-first onboarding

[Terminal walkthrough](#terminal-walkthrough) · [Pasos en español](#pasos-en-español)

## Intent

Ask whether the candidate already has a CV before asking for goals and evidence. When a CV exists, extract supported onboarding information locally, present it as a proposal, and apply it only after the user confirms or corrects it.

The CV is evidence, not authorization to invent preferences. Compensation, exclusions, acceptable work modes, tracker permissions and external-action policy normally still require direct questions.

## Conversation flow

1. Start or resume onboarding and inspect `next_question`.
2. Ask `documents.has_cv` first.
3. If there is no CV to import, or the candidate declines to share it, offer the [blank base CV](#start-with-a-blank-base-cv) and continue with manual questions only if they want to proceed. The blank template itself requires no onboarding state.
4. If true, explain the actual local-host/model boundary: extracted content may be processed by the configured model provider unless the user uses a verified local model. Ask the user to attach the CV or provide a local `.pdf`, `.docx`, `.txt` or `.md` path only if they accept that boundary, then store the path in `documents.primary_cv`.
5. Read the file through the local host's approved file-reading capability; it must extract supported PDF/DOCX text without uploading the CV to an additional document parser, OCR vendor or model service.
6. If the file is scanned and local text extraction is empty, use local OCR only when available and appropriate. Otherwise run `cv-skip` and continue manually.
7. Build proposals only for the allowlisted fields below. Label each proposal `direct` or `inferred` and name the CV section that supports it.
8. Stage the proposals with `cv-propose`. Show the resulting proposal summary to the user.
9. Ask the user to confirm, correct or reject the proposals. Do not call `cv-confirm` before that response.
10. Apply the confirmed set with `cv-confirm`, then ask only for required or optional information the CV could not establish.

## Start with a blank base CV

Choose [English Markdown](../templates/base-cv.en.md) or [Markdown en español](../templates/base-cv.es.md). These are Career Copilot adaptations of the entry blocks and bullet format in the [Harvard College Bullet Point Resume Template](https://careerservices.fas.harvard.edu/resources/bullet-point-resume-template/), not Harvard's Word file. Career Copilot puts contact information above the name and uses this section order: Experience, Leadership & Activities, Education, Skills & Interests. Copy the file into a private folder outside the skill and Git and give it a new filename. Replace the bracketed fields and delete unused fields and sections. If the candidate doesn't want to share any facts, stop personalization and provide only the blank file or copyable text.

- List experience from most recent to oldest. Start each bullet with an action verb, describe your own contribution and add an outcome or metric only if you can verify it. Don't imply sole ownership of team results.
- Use Leadership & Activities for relevant projects, internships or volunteering when appropriate. If education is your strongest qualification, you can move it earlier. Keep only relevant skills, languages, interests or credentials that you can support.
- Keep only the contact details you choose to share. Don't include a full street address, government ID or confidential information. Check the final text for leftover placeholders before sharing.

The shipped template is empty. Copying and editing it requires no workspace setup, account or connector and does not register or review a CV. After reviewing the filled copy, the person can run the separate [local Markdown-to-DOCX export](base-cv-docx-export.md) where available; onboarding does not create a populated CV, change an existing document or send it. Sharing a filled draft with a host may expose it to the configured model provider. Reading the text in order is a useful format check, not a guarantee about any ATS.

## Supported fields

- `profile.display_name`
- `profile.target_roles`
- `profile.target_seniority`
- `profile.target_industries`
- `profile.strengths`
- `profile.verified_evidence`
- `constraints.countries`
- `constraints.locations`

Treat target roles, seniority, industries and eligible locations as **inferred** unless the CV explicitly states an objective, authorization, relocation or work-location preference. A current address is not automatically an eligible search location. Never convert missing information into a proposal.

`profile.verified_evidence` must preserve factual meaning. Do not improve titles, metrics, scope or outcomes.

## Stage proposals

Prefer a temporary JSON file with private permissions rather than embedding candidate data in shell history:

```json
{
  "source_file": "/private/local/path/CV.pdf",
  "proposals": {
    "profile.display_name": {
      "value": "Example Candidate",
      "basis": "direct",
      "source": "header"
    },
    "profile.target_roles": {
      "value": ["Program Director"],
      "basis": "inferred",
      "source": "headline and recent roles"
    },
    "profile.verified_evidence": {
      "value": ["Led the stated transformation program"],
      "basis": "direct",
      "source": "experience"
    }
  }
}
```

```bash
python3.11 -B scripts/onboarding.py \
  --workspace "$WORKSPACE" cv-propose --json-file "$PRIVATE_PROPOSAL_JSON"
```

The source path must match `documents.primary_cv`. Unsupported fields—including compensation, permissions and external-action settings—are rejected.

## Confirm, correct or reject

After the user explicitly confirms the exact summary and no corrections are needed:

```sh
python3.11 -B scripts/onboarding.py --workspace "$WORKSPACE" cv-confirm
```

If the user explicitly corrects or rejects specific proposed values, use the matching overrides or rejected fields, as in this fictional example:

```bash
python3.11 -B scripts/onboarding.py \
  --workspace "$WORKSPACE" cv-confirm \
  --overrides-json '{"profile.target_roles":["Transformation Director"]}' \
  --reject-fields-json '["profile.target_industries"]'
```

An override corrects one proposed value. A rejected field remains unanswered and may be collected manually. The checkpoint records which proposed fields were applied or rejected.

`cv-propose` records the CV's SHA-256 fingerprint. `cv-confirm` recalculates it and refuses to apply proposals if the file changed at the same path. Re-read and restage the CV instead of confirming stale proposals.

Pending proposals created before version 0.4.1 do not have a fingerprint and must also be restaged before confirmation.

Changing `documents.primary_cv` clears fields still attributed to the previous CV and requires a new proposal/confirmation. A field manually edited after confirmation is detached from CV provenance and is preserved.

If local extraction cannot be completed:

```bash
python3.11 -B scripts/onboarding.py \
  --workspace "$WORKSPACE" cv-skip --reason "local text extraction unavailable"
```

## Privacy rules

- Do not copy the source CV into the skill, installed profile or Git clone.
- The CV may remain at its candidate-chosen local path, provided it is outside the installed profile, distribution and any Git repository; the private profile stores only that path and import status.
- Keep proposal files and checkpoints private (`0600`) and delete temporary proposal files after staging.
- Do not retain full extracted CV text in the checkpoint. Store only the proposed values, `direct`/`inferred` basis and source-section labels needed for confirmation.
- The configured host model provider may process extracted CV text; do not claim the entire inference path is local unless it uses a verified local model.
- Never extract or request passwords, tokens, government IDs, financial identifiers or other secrets.

## Terminal walkthrough

Use this route if you want to check the saved state without sending a CV through chat. Open the installed `skills/career-copilot` folder, set `WORKSPACE` to your existing private directory outside Git and the installation, and use `python3.11` or the interpreter you verified runs Python 3.11 or later. These steps don't need an account or model. The commands below that start or answer onboarding save a local checkpoint; the readiness check does not write.

1. [Start or resume](#start-or-resume) and look at `next_question`. Use the same workspace after closing the session; don't reset it to continue.
2. **No CV, or you won't use the original:** [continue without importing](#continue-without-importing). Don't provide the old path. Answer the remaining questions manually if you want, or stop with a [blank editable template](#start-with-a-blank-base-cv). No CV file is created automatically. If you don't want to provide any facts, don't ask for personalized advice. Manual onboarding can finish without a CV; this guide still asks you to review a base CV before seeking tailored recommendations.
3. **Existing CV you choose to use:** after accepting the file-reading and model boundary above, set `CV_FILE` to the absolute path of the local file outside Git and the installation. [Register it](#register-an-existing-file). The checkpoint stores the path; registration does not extract or review it. If you can't read it locally, run [the fallback under Confirm, correct or reject](#confirm-correct-or-reject) rather than uploading it to a separate extraction service. To try another file later, register its new path and review any replaced proposals.
4. **Only if you want to import facts:** inspect the file yourself or authorize the host to read it. Create the JSON shown in [Stage proposals](#stage-proposals) with `source_file` set to the exact registered path. Put it in a private `0600` file and set `PRIVATE_PROPOSAL_JSON` to its absolute path. Include only supported, evidenced values and mark inferences as `inferred`. After staging, look for `cv_import.status: pending_confirmation`; you can close the session and `start` again to recover the proposal. After reviewing those exact values, run the plain `cv-confirm` example under [Confirm, correct or reject](#confirm-correct-or-reject), or specify only the changes you agreed. If the file changed, re-read and restage before confirming. Confirmation applies these values to onboarding; it does not review, edit, or export the CV itself.
5. Complete the remaining onboarding fields and save the profile and rules ([Finish onboarding](#finish-onboarding)). Then [check readiness](#check-readiness) **after** opening the current CV and reviewing its content. Add the review flag only for that check. In `items`, find `id: cv`: a registered file without that confirmation is `review: unverified`, while a registered file found by the checklist with it can report `review: confirmed_this_run`. A missing file isn't reviewed even with the flag. The checklist checks availability, not readability or facts. Use [the separate DOCX export](base-cv-docx-export.md) only if you want an editable copy of reviewed Markdown.

## Pasos en español

Usa esta ruta si quieres comprobar el estado guardado sin mandar un CV por chat. Abre la carpeta instalada `skills/career-copilot`, asigna a `WORKSPACE` la ruta de tu carpeta privada existente fuera de Git y de la instalación, y usa `python3.11` o un intérprete que hayas verificado que corre Python 3.11 o posterior. Estos pasos no necesitan cuenta ni modelo. Iniciar o contestar la configuración guarda un punto de control local; el checklist no escribe.

1. [Inicia o retoma](#start-or-resume) y consulta `next_question` (siguiente pregunta). Usa la misma carpeta al retomar; no reinicies el estado para continuar.
2. **No tienes CV o no quieres usar el anterior:** [continúa sin importar](#continue-without-importing). No proporciones la ruta del archivo anterior. Responde manualmente las preguntas restantes si quieres seguir, o detente con la [plantilla editable en español](../templates/base-cv.es.md). No se genera un CV de forma automática. Si tampoco deseas compartir hechos, detén la personalización. El programa permite terminar sin CV; esta guía pide que revises una base antes de solicitar recomendaciones personalizadas.
3. **Ya tienes un CV y decides usarlo:** autoriza por separado su lectura. Que la extracción sea local no impide que un proveedor en la nube procese el texto si lo usas. Asigna a `CV_FILE` la ruta absoluta de tu archivo local fuera de Git y la instalación, y [regístralo](#register-an-existing-file). El punto de control guarda su ruta; eso no extrae ni revisa el contenido. Si no puede leerse localmente, usa el [comando alterno `cv-skip`](#confirm-correct-or-reject) y continúa manualmente en lugar de subir el original a otro servicio. Si después quieres usar otro archivo, registra su ruta y revisa las nuevas propuestas.
4. **Sólo si quieres importar datos:** lee el documento o autoriza al host a leerlo. En el [ejemplo de propuesta](#stage-proposals), `source_file` debe ser la ruta exacta registrada. Guarda los valores en un JSON privado con permisos `0600` y asigna la ruta absoluta a `PRIVATE_PROPOSAL_JSON`. `direct` significa que consta en el CV; `inferred`, que requiere confirmación. Tras ejecutar la propuesta, `cv_import.status: pending_confirmation` significa que aún no se aplicó; puedes cerrar y usar `start` para recuperarla. Sólo después de revisar esos datos, ejecuta el ejemplo `cv-confirm` sin cambios en [Confirmar, corregir o rechazar](#confirm-correct-or-reject) o incluye sólo los cambios acordados. Si el archivo cambió, vuelve a leerlo y genera otra propuesta antes de confirmar. Confirmar aplica valores a la configuración inicial, no revisa, modifica ni exporta el CV.
5. Completa las preguntas restantes y guarda el perfil y las reglas ([termina la configuración](#finish-onboarding)). Después [consulta el checklist](#check-readiness) **después** de abrir y revisar el CV registrado actual. Usa la bandera de revisión sólo para esa consulta. En `items` busca `id: cv`: el archivo registrado sin confirmación da `review: unverified`; con confirmación y archivo disponible puede dar `review: confirmed_this_run`. Un archivo ausente no queda revisado aunque pases la bandera. El checklist comprueba disponibilidad, no legibilidad ni veracidad. Usa la [exportación a DOCX por separado](base-cv-docx-export.md#español) si quieres una copia editable del Markdown revisado.

### Start or resume

```sh
python3.11 -B scripts/onboarding.py --workspace "$WORKSPACE" start
```

### Continue without importing

Use this answer when the first question asks whether you have a CV you want to use, not as a reset of an existing import. / Usa esta respuesta cuando salga la primera pregunta, no para borrar una importación anterior.

```sh
python3.11 -B scripts/onboarding.py --workspace "$WORKSPACE" answer --field documents.has_cv --json-value false
```

### Register an existing file

```sh
python3.11 -B scripts/onboarding.py --workspace "$WORKSPACE" answer --field documents.has_cv --json-value true
python3.11 -B scripts/onboarding.py --workspace "$WORKSPACE" answer --field documents.primary_cv --value "$CV_FILE"
```

### Finish onboarding

Use the next question from `start`. Set `FIELD` to the exact `next_question.field` and `VALUE` to your answer as valid JSON, for example `FIELD=profile.target_roles` and `VALUE='["Program Director"]'` with fictional data. Use `answer` for the remaining questions and use `finalize` only when `missing` is empty. Expect `status: complete` and the private `profile.yaml` and `rules.yaml` to be saved.

Sigue la pregunta indicada por `start`. Asigna a `FIELD` el identificador exacto de `next_question.field` y a `VALUE` tu respuesta en JSON válido; por ejemplo, `FIELD=profile.target_roles` y `VALUE='["Dirección de programas"]'` con datos ficticios. Corre `answer` para las preguntas restantes y `finalize` sólo si `missing` está vacío. Verifica `status: complete` y que se guardaron `profile.yaml` y `rules.yaml` en tu carpeta.

```sh
python3.11 -B scripts/onboarding.py --workspace "$WORKSPACE" answer --field "$FIELD" --json-value "$VALUE"
```

```sh
python3.11 -B scripts/onboarding.py --workspace "$WORKSPACE" finalize
```

### Check readiness

Set `LANGUAGE` to `en` or `es`. To confirm an actual review, add `--confirm-reviewed-cv` once; omit it for an ordinary check. / Asigna `LANGUAGE` a `en` o `es`. Para confirmar una revisión real, agrega `--confirm-reviewed-cv` sólo a esa consulta; omítela en un chequeo normal.

```sh
python3.11 -B scripts/onboarding.py --workspace "$WORKSPACE" readiness --lang "$LANGUAGE"
```
