# Factual search closure / Cierre factual de la búsqueda (OP-09)

**EN:** Record an explicitly confirmed offer receipt (`offer_received`), acceptance (`offer_accepted`), planned start (`start_planned`) or actual start (`employment_started`). A planned date can be future, but no factual milestone can occur after its confirmation date. None implies another. Use a stable opportunity ID and a short local evidence reference; do not include offer terms, identities, copied communications or credentials.

**ES:** Registra recepción (`offer_received`), aceptación (`offer_accepted`), inicio previsto (`start_planned`) o ingreso efectivo (`employment_started`) sólo con confirmación explícita. La fecha prevista puede ser futura; los hitos factuales no pueden ocurrir después de su confirmación. Ninguno implica otro. Usa el ID estable de la oportunidad y una referencia local breve, sin condiciones de oferta, identidades, correos ni credenciales.

**EN:** To rehearse an offer receipt, run from the installed skill directory with Python 3.11+ and set `WORKSPACE` to a new, empty private directory outside Git and the installation. Choose `LANGUAGE=en` for messages in English. The fictional entry was confirmed on December 15; the view for December 14 must remain empty, even after saving it.

**ES:** Para practicar el registro de una oferta recibida, ejecuta desde el skill instalado con Python 3.11 o posterior y asigna a `WORKSPACE` una carpeta privada nueva y vacía fuera de Git y de la instalación. Elige `LANGUAGE=es` para mensajes en español. La entrada ficticia se confirmó el 15 de diciembre; la vista al 14 debe quedar vacía incluso después de guardarla.

```sh
python3.11 scripts/factual_close.py record --workspace "$WORKSPACE" --lang "$LANGUAGE" \
  < examples/synthetic/factual-close-entry.json
```

**EN:** In this first result, `applied: false` means it has not been saved. Review `before`, `after` and `target`; only if you approve, copy `plan_sha256` to `APPROVED_PLAN`. Run the next block and check `applied: true`. Expect no current entries on the 14th, and exactly one `offer_received` on the 15th. This is receipt, not acceptance or an actual start.

**ES:** En el primer resultado, `applied: false` significa que aún no se guardó. Revisa `before`, `after` y `target`; sólo si lo apruebas, copia `plan_sha256` a `APPROVED_PLAN`. Ejecuta el siguiente bloque y comprueba `applied: true`. Debe haber cero entradas vigentes al día 14 y una sola `offer_received` al día 15. Es recepción, no aceptación ni ingreso efectivo.

```sh
python3.11 scripts/factual_close.py record --workspace "$WORKSPACE" --lang "$LANGUAGE" \
  --apply-sha256 "$APPROVED_PLAN" < examples/synthetic/factual-close-entry.json
python3.11 scripts/factual_close.py view --workspace "$WORKSPACE" --lang "$LANGUAGE" --as-of 2025-12-14
python3.11 scripts/factual_close.py view --workspace "$WORKSPACE" --lang "$LANGUAGE" --as-of 2025-12-15
```

**EN:** `record` previews by default. Review the exact entry and before/after views, then optionally repeat it with `--apply-sha256 <plan_sha256>` and the same input. An existing private directory outside Git is required; `factual-close.json` is created only on approved apply. Each append receives a revision. To correct a milestone, submit a new entry with `supersedes` equal to that opportunity/milestone's current revision, rather than rewriting history. Use `null` for the first entry of a milestone. Historical views filter on confirmation date, inclusive. Corrections are written under the same lock, atomically, with readback. An expired approval is rejected; a fresh identical replay changes nothing.

**ES:** `record` muestra una vista previa. Revisa la entrada y el antes/después; si procede, repite con `--apply-sha256 <plan_sha256>` y la misma entrada. Requiere un directorio privado existente fuera de Git; `factual-close.json` se crea sólo al aplicar un plan aprobado. Cada entrada obtiene una revisión. Para corregir un hito, agrega otra entrada con `supersedes` igual a la revisión vigente de esa oportunidad e hito; no reescribas el historial. Usa `null` para el primer registro de un hito. La vista histórica incluye las confirmaciones hasta la fecha indicada. La escritura es atómica, con bloqueo y lectura de verificación. Una aprobación previa que ya no coincide se rechaza; una repetición idéntica con un plan nuevo no cambia nada.

**EN / ES:** This companion file does not modify the tracker, the conversion ledger or other opportunities. No acceptance, decline, onboarding action or contact is automated. / El archivo complementario no modifica el tracker, el registro de conversiones ni otras oportunidades. No automatiza aceptación, rechazo, incorporación ni contacto.
