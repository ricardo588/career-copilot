# Career Copilot 0.24.0 — Radar de empleo y Codex Desktop

English version: [docs/ROADMAP-0.24.0.md](../ROADMAP-0.24.0.md).

- **Radar de empleo (#59, #60).** Recibe [sugerencias de fuentes](../../skills/career-copilot/references/onboarding-radar-sources.md) y consulta bolsas públicas seleccionadas de Greenhouse y Lever. Revisa los hallazgos antes de añadirlos al tracker privado existente. La búsqueda no postula, contacta ni escribe en el tracker. Calendarizar requiere autorización y configuración separadas.
- **Codex dentro de ChatGPT Desktop en macOS.** [Instala el plugin local](CODEX.md#instalar-en-chatgpt-desktop-en-macos) desde el ZIP versionado de la release. No es una ficha del directorio de OpenAI ni una integración con ChatGPT/Work.
- **Práctica a partir de una brecha confirmada (#57, experimental).** [Previsualiza un plan](../../skills/career-copilot/references/practice-evidence.md) con ejercicio, entregable y fecha de revisión. No guarda el plan ni evalúa el entregable.
- **Eventos confirmados (#58, experimental).** [Previsualiza postulaciones, entrevistas y ofertas confirmadas](../../skills/career-copilot/references/confirmed-events.md) sin inferir el historial ni calcular tasas de conversión.

## Actualizar y volver a la versión anterior

Antes del primer guardado aprobado del Radar en un tracker existente, crea y verifica un respaldo privado del workspace completo. Pausa otros procesos que escriban durante el respaldo o la restauración. Usa `workspace_backup.py` desde tu instalación de confianza con Python 3.11+ y `age`. Apunta `WORKSPACE` a tu carpeta privada actual, `BACKUP` a un archivo nuevo fuera de ella, `AGE_RECIPIENT` a tu clave pública de respaldo y `AGE_IDENTITY` al archivo de identidad privada correspondiente. Conserva el respaldo y la identidad en privado y por separado.

```bash
python3 "$SKILL_DIR/scripts/workspace_backup.py" create --source "$WORKSPACE" --output "$BACKUP" --recipient "$AGE_RECIPIENT"
python3 "$SKILL_DIR/scripts/workspace_backup.py" verify --archive "$BACKUP" --identity "$AGE_IDENTITY"
```

La vista previa no migra el tracker. El primer guardado aprobado agrega `radar_evidence`; `v0.23.0` no acepta esa columna. Para regresar a `v0.23.0`, deja intacta la carpeta migrada, apunta `RESTORED` a **otra carpeta nueva**, restaura y abre esa carpeta con la versión anterior:

```bash
python3 "$SKILL_DIR/scripts/workspace_backup.py" restore --archive "$BACKUP" --identity "$AGE_IDENTITY" --target "$RESTORED"
```

Revisa el tracker restaurado antes de usarlo. Los cambios posteriores al respaldo se conservan en la carpeta migrada; no se transfieren automáticamente. No borres la columna ni sobrescribas el workspace migrado para retroceder. Esta release no cambia las versiones de otros marketplaces ni instalaciones privadas.