# Empieza con un hecho de tu CV

[English](../FIRST-CV.md) · [Guía de usuario](USER-GUIDE.md#5-revisa-o-crea-tu-cv-base)

Usa esta ruta por terminal con un primer CV en Markdown o texto UTF-8. Guarda un hecho revisado, no un CV completo ni una historia. Para PDF, DOCX o un espacio donde ya iniciaste el onboarding, usa los [pasos completos para el CV](../../skills/career-copilot/references/cv-first-onboarding.md#pasos-en-español).

Abre la carpeta instalada `skills/career-copilot`. Asigna a `WORKSPACE` la carpeta privada que ya creaste fuera de Git y de la instalación, y a `CV` la ruta absoluta exacta del archivo que decidiste leer. Usa `python3.11` u otro intérprete que comprobaste que es Python 3.11 o posterior. **No ejecutes `start` antes.** Los fragmentos se muestran en la terminal. Si después los pegas en un asistente, su proveedor de modelo o los registros del host pueden recibirlos.

1. **Previsualiza.** El comando muestra fragmentos numerados; no crea un punto de control. Si sólo querías leer, detente aquí.

   ```sh
   python3.11 -B scripts/onboarding.py --workspace "$WORKSPACE" cv-first-preview --cv "$CV"
   ```

2. **Deja un hecho literal pendiente.** Elige una línea completa. Asigna a `LINE` su número y a `SOURCE_SHA256` el `source_sha256` que mostró esta vista previa. Ejecuta el paso sólo si decidiste guardar esa línea para revisión. No pegues texto del CV como argumento. Comprueba que `cv_import.status` sea `pending_confirmation`.

   ```sh
   python3.11 -B scripts/onboarding.py --workspace "$WORKSPACE" cv-first-stage --cv "$CV" --line "$LINE" --source-sha256 "$SOURCE_SHA256"
   ```

3. **Retoma y confirma por separado.** Consulta el hecho pendiente y el `cv_import.review_id` actual con `status`, incluso en otra terminal con el mismo `WORKSPACE`. Si el texto es correcto y quieres aplicarlo, asigna a `REVIEW_ID` el ID que acabas de ver y ejecuta la segunda línea. Si no quieres aplicarlo, detente después de `status`.

   ```sh
   python3.11 -B scripts/onboarding.py --workspace "$WORKSPACE" status
   python3.11 -B scripts/onboarding.py --workspace "$WORKSPACE" cv-confirm --expect-review-id "$REVIEW_ID"
   ```

Verifica `cv_import.status` después de confirmar: `confirmed` indica que se aplicó el hecho y el CV original no cambia. Continúa con la siguiente pregunta que muestre el resultado. Si cambia el archivo antes de dejar la línea pendiente, repite la vista previa. Si ya hay un punto de control, revísalo con `status`; no lo reinicies para forzar esta ruta. Si la confirmación se rechaza por un ID obsoleto o porque cambió el archivo, detente y consulta el estado pendiente en vez de sustituir el hecho. Prepara la [primera historia STAR](USER-GUIDE.md#73-preparar-las-historias-star-antes-de-buscar-vacantes-activamente) por separado. Esta ruta se verificó en terminal, no con chat autónomo hasta guardar una primera STAR.
