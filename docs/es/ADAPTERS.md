# Adaptadores opcionales

Versión original en inglés: [docs/ADAPTERS.md](../ADAPTERS.md).

Todos los adaptadores son opcionales, están desactivados en la plantilla y empiezan en dry run. Las credenciales, IDs y rutas de vault permanecen locales. Los comandos de esta página usan la ruta de perfil instalado de Hermes; otro host ejecutable debe invocar el mismo script portable desde su propio clon local y preservar el mismo contrato de autorización.

Define una vez la ruta del adaptador instalado:

```bash
ADAPTER="$HOME/.hermes/profiles/<PROFILE>/skills/career-copilot/scripts/adapters.py"
```

## Contrato de seguridad

- Las lecturas pueden ejecutarse cuando el usuario las solicite.
- Las mutaciones muestran un plan salvo que se proporcione explícitamente `--apply`.
- Las mutaciones de Google requieren `--profile <private-profile.yaml>` y se bloquean cuando ese perfil está en `draft_only`.
- Cada mutación hace verificación de lectura posterior.
- El adaptador de Gmail no puede enviar mensajes; el triage lee exactamente un mensaje explícito y guarda sólo evidencia privada revisable.
- El adaptador de Sheets solo actualiza un rango explícito.
- El adaptador de Obsidian rechaza rutas fuera del vault y vaults que sean symlinks o estén dentro de la distribución o de un repositorio Git.

## Prerrequisito de Google Workspace

Instala y autentica un CLI `gws` compatible siguiendo sus instrucciones oficiales. Mantén su archivo de credenciales fuera del repositorio. Comprueba que la CLI esté disponible:

```bash
gws --help
```

Esto comprueba que la CLI responde, no que tenga acceso a la cuenta. Para configurar una integración, verificar una primera lectura o elegir el flujo manual, ve a la [guía de usuario](USER-GUIDE.md#10-configura-integraciones-sólo-cuando-las-necesites).

El adaptador hereda el entorno actual, incluida cualquier variable de entorno del archivo de credenciales que requiera la instalación local de `gws`.

## Google Sheets

Leer:

```bash
python3 "$ADAPTER" sheets-read \
  --sheet-id "$CAREER_COPILOT_SHEET_ID" \
  --range 'Applications!A1:P10'
```

Reconciliar un registro del tracker (sólo lectura; **no existe la opción
`--apply`**):

```bash
python3 "$ADAPTER" sheets-reconcile \
  --sheet-id "$CAREER_COPILOT_SHEET_ID" \
  --range 'Applications!A1:I500' \
  --header-row 1 \
  --fields-json '{"business_id":"No","company":"Company","role":"Role","location":"Location","canonical_url":"Canonical URL","external_job_id":"External Job ID","status":"Status","priority":"Priority","notes":"Notes"}' \
  --record-json '{"business_id":"1","company":"Example Company","role":"Program Director","location":"Mexico City","canonical_url":"https://jobs.example.test/1","external_job_id":"SYN-1","status":"identified","priority":"medium","notes":""}'
```

El rango debe iniciar exactamente en la fila del encabezado. El comando lee una
vez, deriva las filas físicas desde ese rango explícito y devuelve un
`create_plan`, `update_plan`, `no_change` o una decisión de bloqueo. Nunca llama
a un endpoint de escritura de Sheets. Consulta la referencia del skill para el
mapeo privado y el contrato de integridad.

### Reconciliar, revisar y aplicar un plan aprobado

`sheets-reconcile-apply` primero funciona como dry run. Devuelve los rangos de
celdas exactos, valores anteriores/nuevos de la reconciliación, auditoría de
integridad y un `approval_sha256`. Revisa esos valores antes de cualquier acción.

```bash
python3 "$ADAPTER" sheets-reconcile-apply \
  --sheet-id "$CAREER_COPILOT_SHEET_ID" \
  --range 'Applications!A1:I500' \
  --header-row 1 \
  --fields-json "$FIELDS_JSON" \
  --record-json "$RECORD_JSON"
```

Para escribir, repite exactamente los argumentos revisados y agrega `--apply`,
el hash devuelto, un workspace privado y un perfil con modo
`confirm_each_external`:

```bash
python3 "$ADAPTER" sheets-reconcile-apply \
  --sheet-id "$CAREER_COPILOT_SHEET_ID" \
  --range 'Applications!A1:I500' \
  --header-row 1 \
  --fields-json "$FIELDS_JSON" \
  --record-json "$RECORD_JSON" \
  --approved-plan-sha256 '<HASH_DEL_DRY_RUN_REVISADO>' \
  --profile "$HOME/Documents/CareerCopilot/profile.yaml" \
  --workspace "$HOME/Documents/CareerCopilot" \
  --apply
```

La llamada con apply vuelve a leer el rango vivo y recalcula el plan. Se bloquea
antes de escribir si el hash del plan actual difiere del hash revisado. Sólo
acepta un rectángulo A1 cerrado con nombre de pestaña, escribe únicamente las
celdas modificadas, vuelve a leer cada celda modificada y agrega eventos mínimos
de auditoría privada. Nunca envía una aplicación ni contacto externo.

El hash de aprobación queda ligado al ID exacto del spreadsheet sin revelar ese
ID en la salida. Un plan coincidente sin cambios devuelve `no_change` y no hace
ninguna mutación externa ni escribe auditoría.

Vista previa de una actualización:

```bash
python3 "$ADAPTER" sheets-update \
  --sheet-id "$CAREER_COPILOT_SHEET_ID" \
  --range 'Applications!A2:B2' \
  --values-json '[["Example Company","Program Director"]]' \
  --profile "$HOME/Documents/CareerCopilot/profile.yaml"
```

Aplica solo después de confirmar la hoja, el rango y los valores:

```bash
# Solo `confirm_each_external`: agrega --apply después de la confirmación exacta.
```

El adaptador lee de vuelta el mismo rango y falla si los valores difieren.

## Gmail

Para la **bandeja por reglas de la candidata a v1**, usa el [lector dedicado y flujo local sin red](../../skills/career-copilot/references/gmail-inbox.md). Gmail siempre es de solo lectura. Una aprobación separada permite escribir cambios seleccionados en el CSV local, sin habilitar escrituras en Gmail.

Buscar y leer:

```bash
python3 "$ADAPTER" gmail-search --query 'newer_than:7d (recruiter OR application)'
python3 "$ADAPTER" gmail-get --message-id '<MESSAGE_ID>'
```

Vista previa de marcar un mensaje ya atendido como leído. La respuesta incluye un `approval_sha256` ligado a ese mensaje y usuario:

```bash
python3 "$ADAPTER" gmail-mark-read \
  --message-id '<MESSAGE_ID>' \
  --profile "$HOME/Documents/CareerCopilot/profile.yaml"
```

En `confirm_each_external`, aplica sólo con el hash exacto revisado, un workspace privado y una relectura actual que confirme que el mensaje continúa sin leer:

```bash
python3 "$ADAPTER" gmail-mark-read \
  --message-id '<MESSAGE_ID>' \
  --profile "$HOME/Documents/CareerCopilot/profile.yaml" \
  --workspace "$HOME/Documents/CareerCopilot" \
  --approved-plan-sha256 '<HASH_DEL_DRY_RUN_REVISADO>' \
  --apply
```

En `draft_only`, el adaptador bloquea la mutación antes de cualquier solicitud a Gmail. Una aplicación exitosa confirma que la etiqueta `UNREAD` ya no está presente.

Clasifica un solo mensaje explícito sin mutar Gmail:

```bash
python3 "$ADAPTER" gmail-triage \
  --message-id '<MESSAGE_ID>' \
  --account-ref me \
  --workspace "$HOME/Documents/CareerCopilot"
```

El triage escribe únicamente un ledger privado mínimo y devuelve una propuesta revisable; repetir el mensaje devuelve el no-op idempotente `already_processed`. Un ledger corrupto o una colisión de fingerprint bloquean el flujo para revisión humana. Nunca infiere un hecho para el tracker desde el texto. Para registrar un hecho, proporciona un `--supported-fact` revisado explícitamente y exactamente uno entre `--excerpt` mínimo o un `--content-sha256` SHA-256 de 64 caracteres en minúsculas.

Vincula una referencia opaca de evidencia revisada con una propuesta determinista del tracker. Este comando es de sólo lectura y no puede modificar Gmail, un tracker CSV, Sheets ni un tracker remoto:

```bash
python3 "$ADAPTER" gmail-reconcile \
  --snapshot-json "$TRACKER_SNAPSHOT_JSON" \
  --fields-json "$FIELDS_JSON" \
  --record-json "$REVIEWED_RECORD_JSON" \
  --evidence-ref 'evidence/gmail-evidence.jsonl#<EVIDENCE_UUID>'
```

Quien lo ejecuta debe resolver la identidad destino y revisar la decisión devuelta. Ambigüedad de identidad, colisiones y evidencia insuficiente siguen siendo estados de bloqueo, no actualizaciones automáticas del tracker.

Enviar, responder, reenviar y crear borradores están intencionalmente no soportados en esta versión del adaptador. Career Copilot puede preparar texto local de borrador, pero un flujo de trabajo aprobado separado debe encargarse de la transmisión.

## Obsidian

Vista previa de escritura de una nota:

```bash
python3 "$ADAPTER" obsidian-write \
  --vault "$OBSIDIAN_VAULT_PATH" \
  --relative-path 'CareerCopilot/Interview Brief.md' \
  --content-file '/path/to/local/interview-brief.md'
```

Espera `status: dry_run`, la ruta relativa y `approval_sha256`. La vista previa no muestra el Markdown, no crea la nota ni comprueba si se reemplazará una nota existente. Revisa por separado el Markdown fuente y el destino. Una escritura aprobada puede reemplazar una nota; usa un destino nuevo salvo que quieras sustituirla y tengas respaldo. Para aplicar se necesitan el hash revisado, un perfil privado con `confirm_each_external` y un workspace privado. El adaptador escribe de forma atómica, vuelve a leer la nota exacta y conserva una auditoría mínima. Las escrituras rechazan vaults que sean symlinks o estén dentro de Git o de la distribución. La proyección local a Kanban descrita abajo no es una sincronización remota.

```bash
python3 "$ADAPTER" obsidian-write \
  --vault "$OBSIDIAN_VAULT_PATH" \
  --relative-path 'CareerCopilot/Interview Brief.md' \
  --content-file '/path/to/local/interview-brief.md' \
  --profile "$HOME/Documents/CareerCopilot/profile.yaml" \
  --workspace "$HOME/Documents/CareerCopilot" \
  --approved-plan-sha256 '<HASH_DEL_DRY_RUN_REVISADO>' \
  --apply
```

### Kanban opcional de Obsidian

`obsidian-kanban-project` proyecta un artefacto revisado hacia un tablero local usando la gramática Markdown pública de Obsidian Kanban (`kanban-plugin: board`, lanes `##`, tarjetas Markdown y bloque de settings). Nunca escanea el vault, importa contenido del tablero, sincroniza ni toma el tablero como autoridad del tracker.

Primero previsualiza; no escribe:

```bash
python3 "$ADAPTER" obsidian-kanban-project \
  --vault "$OBSIDIAN_VAULT_PATH" \
  --relative-path 'CareerCopilot/Board.md' \
  --lane 'To do' \
  --artifact-json '{"artifact_ref":"evidence/gmail-evidence.jsonl#<UUID>","card_text":"Resumen sintético revisado"}'
```

El plan liga vault canónico, ruta relativa, fingerprint vigente del tablero, lane, referencia opaca del artefacto, marcador opaco generado de tarjeta y payload Markdown exacto. Para escribir, repite exactamente los argumentos revisados con `--profile`, `--workspace`, `--approved-plan-sha256` y `--apply`. El vault debe ser privado, sin symlink y fuera de Git/distribución; el tablero vigente debe coincidir todavía con el plan revisado. El adaptador escribe atómicamente y verifica readback exacto.

## Pruebas sin cuentas

`tests/test_adapters.py` usa runners de comando falsos para Google y un vault local temporal para Obsidian. CI nunca necesita credenciales de cuenta.
