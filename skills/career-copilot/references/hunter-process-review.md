# Hunter process review

[Commands](#commands) · [Español](#español)

`hunter_process_review.py` creates local, deterministic review artifacts from an **explicit local snapshot**. It is designed for private workspaces only.

## Boundary

The command never opens URLs, queries Google Sheets, reads credentials or environment variables, invokes a browser, sends messages, applies, writes a tracker, or mutates its inputs. It uses no network or subprocess path.

Inputs and outputs are private candidate data. Keep them outside the Career Copilot distribution repository and any Git repository. Repository fixtures are synthetic and use `example.test` only.

## Inputs

- `--snapshot`: JSON export with `metadata`, `headers`, and physical `rows`.
- `--mapping`: mapping YAML following `templates/hunter-process-mapping.template.yaml`.
- `--workspace`: canonical private workspace that bounds output paths.
- `--as-of`: ISO date (`YYYY-MM-DD`) used only for deterministic review.
- `--output-json`, `--output-md`: distinct absolute paths below `--workspace`.

The mapping must contain exactly the ten logical fields. Headers are exact and fail closed when missing, duplicate, or padded. Unknown snapshot columns are tolerated but never copied into the normalized analysis.

## Commands

Start with the [synthetic demo](#synthetic-demo). For your own copy, set `WORKSPACE` to the absolute path of the existing private directory outside Git and the installation, then put the snapshot and mapping inside it. Use Python 3.11 or later from the installed skill directory. These example names are private paths to choose, not provider URLs. In the second example, set `OPPORTUNITY_ID` to the actual `No` in the snapshot, not its spreadsheet row number. Include `--context` only if you prepared that optional private JSON.

```bash
python3.11 -B scripts/hunter_process_review.py report \
  --snapshot "$WORKSPACE/snapshot.json" \
  --mapping "$WORKSPACE/hunter-process-mapping.yaml" \
  --workspace "$WORKSPACE" \
  --as-of 2026-11-23 \
  --output-json "$WORKSPACE/reports/review.json" \
  --output-md "$WORKSPACE/reports/review.md"
```

```bash
python3.11 -B scripts/hunter_process_review.py packet \
  --snapshot "$WORKSPACE/snapshot.json" \
  --mapping "$WORKSPACE/hunter-process-mapping.yaml" \
  --context "$WORKSPACE/decision-context.json" \
  --workspace "$WORKSPACE" \
  --opportunity-id "$OPPORTUNITY_ID" \
  --as-of 2026-11-23 \
  --output-json "$WORKSPACE/reports/packet.json" \
  --output-md "$WORKSPACE/reports/packet.md"
```

Outputs are refused if they exist unless `--overwrite` is explicit. The command rejects symlink workspaces, symlinked output paths, paths outside the workspace, and paths in a Git/distribution repository. It creates private directories as `0700` and files as `0600` where supported.

`packet` accepts only one existing, valid, unambiguous `No`. Context is optional and schema-versioned; unknown top-level fields are rejected. A contact signal never grants contact, referral, reference, introduction, or follow-up authorization.

## Interpretation

A report distinguishes snapshot facts, data-quality signals, and external unknowns. URL tracking parameters are removed only for duplicate comparison; the original URL is retained in a decision packet. A contact in the snapshot is always an unverified signal unless the supplied Human Path artifact provides exact identity, current company, a direct source, and a valid retrieval date.

The generated recommendation is local review guidance only. Every packet includes: `Borrador/revisión solamente. Ricardo debe aprobar y ejecutar cualquier acción externa exacta.`

Open the JSON and Markdown outputs. Check that the report distinguishes data quality from missing external evidence, and that a packet is scoped to the expected `No`. If a header or ID is rejected, check the mapping and the snapshot instead of guessing; to rerun, choose new names rather than overwriting earlier evidence. If you don't have a snapshot, use a private worksheet for observed facts, unknowns and a next step; that doesn't create a product record.

## Synthetic demo

Set `WORKSPACE` to an absolute path of an empty private test directory created before running. From the installed skill directory, copy the fictional inputs, run the report and then inspect one record. / Usa `WORKSPACE` para una carpeta privada de prueba, absoluta, existente y vacía. Desde el directorio del skill instalado, copia los ejemplos, genera el reporte y revisa un registro.

```bash
cp -n examples/synthetic/hunter-process-snapshot.json "$WORKSPACE/snapshot.json"
cp -n examples/synthetic/hunter-process-mapping.yaml "$WORKSPACE/hunter-process-mapping.yaml"
cp -n examples/synthetic/hunter-process-context.json "$WORKSPACE/decision-context.json"
OPPORTUNITY_ID=1
python3.11 -B scripts/hunter_process_review.py report \
  --snapshot "$WORKSPACE/snapshot.json" \
  --mapping "$WORKSPACE/hunter-process-mapping.yaml" \
  --workspace "$WORKSPACE" --as-of 2026-11-23 \
  --output-json "$WORKSPACE/review.json" --output-md "$WORKSPACE/review.md"
python3.11 -B scripts/hunter_process_review.py packet \
  --snapshot "$WORKSPACE/snapshot.json" \
  --mapping "$WORKSPACE/hunter-process-mapping.yaml" \
  --context "$WORKSPACE/decision-context.json" \
  --workspace "$WORKSPACE" --as-of 2026-11-23 --opportunity-id "$OPPORTUNITY_ID" \
  --output-json "$WORKSPACE/packet.json" --output-md "$WORKSPACE/packet.md"
```

## Español

Si ya llevas un seguimiento aparte, puedes revisar una **copia local** de la hoja: el comando no se conecta a Sheets, abre enlaces, usa credenciales ni cambia el tracker. Guarda dentro de la carpeta privada fuera de Git y de la instalación tres entradas: una copia JSON con `metadata`, `headers` y `rows`; un mapeo YAML con los diez campos de la [plantilla](../templates/hunter-process-mapping.template.yaml); y, opcionalmente para el expediente, un contexto JSON. Los encabezados deben coincidir exactamente, sin duplicados ni espacios extras. Para el expediente usa el `No` exacto del registro, no el número físico de la fila. Una señal de contacto no es identidad verificada ni permiso para contactar.

Desde el skill instalado y con Python 3.11 o posterior, prueba el [ejemplo ficticio](#synthetic-demo) en una carpeta vacía. Para tus datos usa las mismas opciones con tus archivos privados, omitiendo `--context` si no lo usas. `--as-of` es la fecha de corte de la revisión, no prueba de vigencia. Guarda JSON y Markdown en rutas nuevas dentro de la carpeta privada y vuelve a abrirlos: el reporte debe separar hechos de la copia, señales de calidad e incógnitas externas; el expediente debe limitarse al `No` elegido. Si rechaza un encabezado o ID, corrige el mapeo o la copia; para volver a correr, cambia los nombres de salida y no sobrescribas la evidencia anterior. Si no tienes una copia, anota hechos, incógnitas y un siguiente paso en privado. El reporte no aplica, envía ni ejecuta su recomendación.
