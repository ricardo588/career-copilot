# Schedule Radar searches / Calendarizar búsquedas del Radar

## Español

`radar_schedule.py` ejecuta la [búsqueda pública de Greenhouse y Lever](radar-search.md) en los días y a la hora local que configures. **No se activa al instalar el skill.** Se guarda un calendario por workspace privado: zona horaria IANA, hora `HH:MM` y días ISO de `1` (lunes) a `7` (domingo). La [plantilla](../examples/synthetic/radar-schedule-config.json) viene desactivada, con tableros ficticios. `enabled: true` debe formar parte de la configuración aprobada para permitir una ejecución futura.

El planificador externo sólo llama `tick --fetch`; la hora efectiva se calcula dentro del script. En un día elegido, corre en el primer chequeo a partir de la hora configurada. Si el equipo duerme y vuelve ese mismo día, puede ejecutarse entonces. No repone días anteriores, no reintenta ese día si falla ni permite ejecuciones juntas tras un cambio de zona/horario (mínimo 20 horas entre intentos). Dos invocaciones concurrentes no duplican la corrida. Al adelantar la hora por cambio de horario, se usa el primer chequeo después del salto; al repetir una hora, el día ya reclamado no se vuelve a ejecutar.

La agenda guarda sólo configuración, estado y el último reporte terminado en `.radar-schedule/` del workspace. Si la ejecución se interrumpe, `status` conserva la marca `started` y la fecha del reporte anterior. Un reporte parcial registra los fallos sin convertir ausencias en cierres. **Las ejecuciones no leen ni modifican `tracker.csv`** y no postulan, contactan, mandan avisos ni sincronizan Sheets. `report` devuelve una instantánea local; para registrarla en el tracker sigue el flujo separado `record-batch` con vista previa. El tracker sigue siendo la fuente de verdad.

## English

Configure one schedule per private workspace: IANA timezone, local `HH:MM`, ISO weekdays (`1` Monday through `7` Sunday) and the existing public ATS search criteria. The bundled example is disabled and uses fictional boards. Nothing is installed or scheduled automatically. No network access occurs during configuration or default `tick` preview. A due, enabled `tick --fetch` claims the local day before attempting any GET; concurrent polls or restarts cannot retry that day. It uses the same bounded public search, never reads or writes `tracker.csv`, and saves one latest finished report. A machine that is off has no catch-up for past days. There is a minimum 20-hour interval after the previous claim to prevent duplicate runs after time changes. Pausing preserves the report and same-day claim; a fetch already in progress may finish before pause completes. Resume via an approved configuration with `enabled: true`.

## Commands / Comandos

**English.** Rehearse with a disposable `WORKSPACE` and `SCHEDULE_JSON` pointing to the disabled fictional example. Set `SKILL_DIR` to the installed skill, and use `python3.11` or a verified Python 3.11+ interpreter. `configure` previews the time, zone and destinations without saving or calling them. `status` shows what's already saved (`not_configured` in a new workspace).

**Español.** Practica con un `WORKSPACE` desechable y `SCHEDULE_JSON` apuntando al ejemplo ficticio desactivado. Asigna a `SKILL_DIR` la ruta del skill instalado y usa `python3.11` o un intérprete verificado de Python 3.11 o posterior. `configure` muestra la hora, zona y destinos sin guardarlos ni consultarlos. `status` muestra lo que ya existe (`not_configured` en un workspace nuevo).

```bash
SCHEDULE="$SKILL_DIR/scripts/radar_schedule.py"
python3.11 "$SCHEDULE" --workspace "$WORKSPACE" configure < "$SCHEDULE_JSON"
python3.11 "$SCHEDULE" --workspace "$WORKSPACE" status
```

**English.** If you approve the exact configuration, set `SCHEDULE_PLAN` to its `plan_sha256`. After saving the disabled example, `status` and the no-fetch `tick` show `paused`; `report` shows `no_report` until a real run finishes. If approval is rejected because the configuration changed, preview again. For real use, start with a private copy, select real public boards, and review an enabled plan separately. Use absolute paths and an installed interpreter, workspace and skill that remain accessible to your launcher, plus the named IANA zone. Saving an enabled plan does not install a launcher.

**Español.** Si apruebas la configuración exacta, asigna su `plan_sha256` a `SCHEDULE_PLAN`. Tras guardar el ejemplo desactivado, `status` y `tick` sin consulta muestran `paused`; `report` muestra `no_report` hasta que termine una ejecución real. Si el plan se rechaza porque cambió la configuración, genera otra vista previa. Para usarlo de verdad, parte de una copia privada, elige tableros públicos reales y revisa por separado el plan habilitado. Necesitas rutas absolutas y un intérprete, workspace y skill accesibles para tu lanzador, además de la zona IANA indicada. Guardar un plan habilitado no instala el lanzador.

```bash
python3.11 "$SCHEDULE" --workspace "$WORKSPACE" configure --apply-sha256 "$SCHEDULE_PLAN" < "$SCHEDULE_JSON"
python3.11 "$SCHEDULE" --workspace "$WORKSPACE" status
python3.11 "$SCHEDULE" --workspace "$WORKSPACE" tick
python3.11 "$SCHEDULE" --workspace "$WORKSPACE" report
```

**Host setup / Configuración del lanzador:**

- **macOS:** `python3.11 "$SCHEDULE" --workspace "$WORKSPACE" launchd-plist` prints a LaunchAgent with a unique label for that path, absolute arguments, and a 300-second interval. This command **does not register or load** anything. After approving your schedule, save that output as a plist under the same user's `~/Library/LaunchAgents/`, lint with `plutil -lint`, then load it with `launchctl bootstrap gui/$(id -u) <plist-path>` and inspect `launchctl print gui/$(id -u)/<Label>`. It runs only when that user/session is available; `RunAtLoad` checks whether today's slot is already due. `launchctl bootout gui/$(id -u)/<Label>` unloads that exact job. Don't install as root.
- **Linux / POSIX cron:** a user cron job may run the same command every five minutes: `*/5 * * * * /absolute/python3 /absolute/radar_schedule.py --workspace /absolute/private-workspace tick --fetch >/dev/null 2>&1`. Shell-quote paths with spaces and use trusted local paths. This is a recipe; this CLI does not edit crontab. Use `status`/`report` to inspect runs rather than emailing output. The shell/agent is not responsible for time-zone math.
- **macOS (ES):** El comando `launchd-plist` sólo imprime el archivo, no registra nada. Después de aprobar el horario, guarda la salida en `~/Library/LaunchAgents/` de tu usuario, comprueba el archivo con `plutil -lint` y usa los comandos de registro, consulta y retiro de arriba con la ruta y etiqueta exactas. La sesión de ese usuario debe estar disponible. Al cargarlo se consulta si ya corresponde ejecutar hoy; no lo instales como root.
- **Linux / POSIX cron (ES):** La línea de ejemplo de arriba llama al script cada cinco minutos con tu usuario; Career Copilot no edita crontab. Usa rutas confiables y entrecomilla las que tengan espacios. Consulta `status` y `report` en lugar de enviar la salida por correo. La zona horaria la calcula el script.

**Pause and verify / Pausar y verificar:**

```bash
python3.11 "$SCHEDULE" --workspace "$WORKSPACE" pause
python3.11 "$SCHEDULE" --workspace "$WORKSPACE" status
```

**English.** `status: paused` means later ticks cannot start a read. To stop launcher checks too, unload the exact LaunchAgent or remove only that cron line. Resume with a newly approved enabled plan. Do not delete the state to retry; use the separate on-demand search if you intend another read.

**Español.** `status: paused` significa que los siguientes chequeos no pueden iniciar una consulta. Para quitar también los chequeos del lanzador, retira ese LaunchAgent con `launchctl bootout` o elimina sólo esa línea de cron. Reanuda con un nuevo plan habilitado y aprobado. No borres el estado para reintentar; usa la búsqueda bajo demanda si quieres hacer otra consulta.

The schedule, launch target, and private report must not be committed or included in a distribution. A workspace relocated to a different path requires regenerating its launcher rather than keeping both active. Treat source text as untrusted and keep reports local.

No guardes en Git ni distribuyas el horario, el lanzador ni el reporte privado. Si cambias la ruta del workspace, regenera el lanzador en vez de dejar ambos activos. Trata el texto de las fuentes como datos no confiables y conserva los reportes en local.
