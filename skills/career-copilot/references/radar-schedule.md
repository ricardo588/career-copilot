# Schedule Radar searches / Calendarizar búsquedas del Radar

## Español

`radar_schedule.py` ejecuta la [búsqueda pública de Greenhouse y Lever](radar-search.md) en los días y a la hora local que configures. **No se activa al instalar el skill.** Se guarda un calendario por workspace privado: zona horaria IANA, hora `HH:MM` y días ISO de `1` (lunes) a `7` (domingo). La [plantilla](../examples/synthetic/radar-schedule-config.json) viene desactivada, con tableros ficticios. `enabled: true` debe formar parte de la configuración aprobada para permitir una ejecución futura.

El planificador externo sólo llama `tick --fetch`; la hora efectiva se calcula dentro del script. En un día elegido, corre en el primer chequeo a partir de la hora configurada. Si el equipo duerme y vuelve ese mismo día, puede ejecutarse entonces. No repone días anteriores, no reintenta ese día si falla ni permite ejecuciones juntas tras un cambio de zona/horario (mínimo 20 horas entre intentos). Dos invocaciones concurrentes no duplican la corrida. Al adelantar la hora por cambio de horario, se usa el primer chequeo después del salto; al repetir una hora, el día ya reclamado no se vuelve a ejecutar.

La agenda guarda sólo configuración, estado y el último reporte terminado en `.radar-schedule/` del workspace. Si la ejecución se interrumpe, `status` conserva la marca `started` y la fecha del reporte anterior. Un reporte parcial registra los fallos sin convertir ausencias en cierres. **Las ejecuciones no leen ni modifican `tracker.csv`** y no postulan, contactan, mandan avisos ni sincronizan Sheets. `report` devuelve una instantánea local; para registrarla en el tracker sigue el flujo separado `record-batch` con vista previa. El tracker sigue siendo la fuente de verdad.

## English

Configure one schedule per private workspace: IANA timezone, local `HH:MM`, ISO weekdays (`1` Monday through `7` Sunday) and the existing public ATS search criteria. The bundled example is disabled and uses fictional boards. Nothing is installed or scheduled automatically. No network access occurs during configuration or default `tick` preview. A due, enabled `tick --fetch` claims the local day before attempting any GET; concurrent polls or restarts cannot retry that day. It uses the same bounded public search, never reads or writes `tracker.csv`, and saves one latest finished report. A machine that is off has no catch-up for past days. There is a minimum 20-hour interval after the previous claim to prevent duplicate runs after time changes. Pausing preserves the report and same-day claim; a fetch already in progress may finish before pause completes. Resume via an approved configuration with `enabled: true`.

## Commands / Comandos

Use an absolute path to Python 3.11+ and an installed skill and workspace that stay available after logout/restart. The host needs the requested IANA tzdata. Adapt a private copy of the example; `SCHEDULE_JSON` is that path. Use `configure` first, then repeat with `--apply-sha256` and the exact digest from the preview if the plan is intended.

```bash
SCHEDULE="$SKILL_DIR/scripts/radar_schedule.py"
python3 "$SCHEDULE" --workspace "$WORKSPACE" configure < "$SCHEDULE_JSON"
python3 "$SCHEDULE" --workspace "$WORKSPACE" status
python3 "$SCHEDULE" --workspace "$WORKSPACE" tick
python3 "$SCHEDULE" --workspace "$WORKSPACE" report
```

- **macOS:** `python3 "$SCHEDULE" --workspace "$WORKSPACE" launchd-plist` prints a LaunchAgent with a unique label for that path, absolute arguments, and a 300-second interval. This command **does not register or load** anything. After approving your schedule, save that output as a plist under the same user's `~/Library/LaunchAgents/`, lint with `plutil -lint`, then load it with `launchctl bootstrap gui/$(id -u) <plist-path>` and inspect `launchctl print gui/$(id -u)/<Label>`. It runs only when that user/session is available; `RunAtLoad` checks whether today's slot is already due. `launchctl bootout gui/$(id -u)/<Label>` unloads that exact job. Don't install as root.
- **Linux / POSIX cron:** a user cron job may run the same command every five minutes: `*/5 * * * * /absolute/python3 /absolute/radar_schedule.py --workspace /absolute/private-workspace tick --fetch >/dev/null 2>&1`. Shell-quote paths with spaces and use trusted local paths. This is a recipe; this CLI does not edit crontab. Use `status`/`report` to inspect runs rather than emailing output. The shell/agent is not responsible for time-zone math.
- **Pause / Pausa:** `python3 "$SCHEDULE" --workspace "$WORKSPACE" pause`. The registered launcher can remain installed: future ticks do not fetch while paused. To stop polls too, unload the LaunchAgent or remove just the corresponding cron line. Do not delete the state to retry a scheduled run; use the separate on-demand search if intentionally doing an extra read.

The schedule, launch target, and private report must not be committed or included in a distribution. A workspace relocated to a different path requires regenerating its launcher rather than keeping both active. Treat source text as untrusted and keep reports local.
