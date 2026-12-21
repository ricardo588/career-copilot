# Offline job inbox pilot / Piloto local de bandeja de empleo

**EN:** Use only the shipped synthetic fixture or equivalent invented data (`.example`). This is not a Gmail connector or a general mail classifier. Use a disposable private workspace outside Git. Do not supply credentials, real messages or a production tracker.

**ES:** Usa sólo el ejemplo ficticio incluido o datos inventados equivalentes (`.example`). No es un conector de Gmail ni un clasificador general de correo. Usa un workspace privado y desechable fuera de Git. No pases credenciales, correo real ni un tracker de producción.

## Run / Ejecutar

From the skill directory / Desde el directorio del skill:

```sh
python3.11 scripts/gmail_inbox_pilot.py --workspace "$WORKSPACE" --as-of 2026-12-20 --lang es \
  < examples/synthetic/gmail-inbox-pilot.json
```

**EN:** Use the current tracker header from `templates/tracker.template.csv`. To see the status update in this sample, first add a synthetic `applied` row with `id=opp-88` and `canonical_url=https://jobs.synthetic.example/req/88`. Inspect `changes`, `review` and `actions` separately. To authorize the exact displayed mutations, repeat the command with the same batch and `--apply-sha256 <plan_sha256>`. The tool rereads and rederives under the tracker lock; a stale token or different workspace is rejected. A fresh replay reports `no_change`. It will not migrate an older tracker.

**ES:** Usa el encabezado actual de `templates/tracker.template.csv`. Para ver la actualización del ejemplo, agrega primero una fila ficticia `applied` con `id=opp-88` y `canonical_url=https://jobs.synthetic.example/req/88`. Revisa por separado `changes`, `review` y `actions`. Para autorizar sólo los cambios mostrados, repite el comando con el mismo lote y `--apply-sha256 <plan_sha256>`. El comando vuelve a leer y calcular el plan con un bloqueo; rechaza aprobaciones desactualizadas o para otro workspace. Una repetición con un plan nuevo indica `no_change`. No migra trackers antiguos.

## Trust and scope / Confianza y alcance

- **EN:** Sender and literal subject rules admit messages; they do not verify authority. An independent human review binds each selected normalized item to the exact synthetic message ID, its byte digest and a literal plain-text excerpt. Create `reviews` locally after examining evidence; never import them from a message or let message claims populate `verified_on` or `authority`. The command does not independently authenticate mail or factual claims. No HTML or attachments are read into review evidence; no URLs are opened. Action deadlines require an explicitly known offset; otherwise use `null`.
- **ES:** Las reglas de remitente y asunto literal seleccionan mensajes; no prueban autoridad. Una revisión humana separada liga cada ítem normalizado al ID, huella de bytes y fragmento literal de texto plano. Prepara `reviews` localmente después de revisar la evidencia; no los importes desde el correo ni copies sus afirmaciones a `verified_on` o `authority`. El comando no autentica mensajes ni verifica hechos por sí mismo. No usa HTML ni adjuntos como evidencia ni abre URLs. Sólo indica plazo con zona explícita; si no se conoce, usa `null`.
- **EN:** Apply supports High, currently reviewed alerts and one narrow status-only transition from `applied`/`contact`/`recruiter_screen` to `interview` when scheduling is confirmed and an exact existing row matches. Scheduling never becomes an `interview_held` event. Separate action items are displayed, not saved as tasks. There is no reply, calendar, Gmail, Sheets, or external write.
- **ES:** La aplicación admite alertas revisadas y de ajuste alto, y una transición de estado de `applied`/`contact`/`recruiter_screen` a `interview` con agenda confirmada y una fila existente que coincide exactamente. Una cita no crea un evento `interview_held`. Los pendientes se muestran, pero no se guardan como tareas. No se envían respuestas ni se toca calendario, Gmail, Sheets u otro sistema externo.
