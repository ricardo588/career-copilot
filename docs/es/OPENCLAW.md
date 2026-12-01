# Distribución para OpenClaw

Original English version: [docs/OPENCLAW.md](../OPENCLAW.md).

## Ruta de instalación soportada: skill de workspace

El source canónico de Career Copilot para OpenClaw es [`skills/career-copilot/`](../../skills/career-copilot/). OpenClaw descubre un `SKILL.md` en cualquier ubicación bajo el directorio `skills/` del workspace de un agente. Instala un release revisado en el **workspace existente del agente OpenClaw que debe usar Career Copilot**; nunca uses un workspace de candidato como workspace del agente.

```bash
# Conserva el checkout fuente fuera de datos de candidato y fíjalo a un release revisado.
git clone --depth 1 --branch v0.19.1 \
  https://github.com/ricardo588/career-copilot.git "$HOME/src/career-copilot"

# Deben nombrar al agente OpenClaw objetivo existente y su workspace configurado.
OPENCLAW_AGENT="id-de-tu-agente-openclaw"
OPENCLAW_WORKSPACE="/ruta/absoluta/al-workspace-del-agente-openclaw"
mkdir -p "$OPENCLAW_WORKSPACE/skills"
cp -R "$HOME/src/career-copilot/skills/career-copilot" \
  "$OPENCLAW_WORKSPACE/skills/career-copilot"

openclaw skills --agent "$OPENCLAW_AGENT" check
openclaw skills --agent "$OPENCLAW_AGENT" info career-copilot
```

Inicia una sesión nueva después de que aparezca el skill. Si un Gateway activo conserva un snapshot anterior de skills, reinícialo antes de probar la copia nueva.

Para actualizar, clona un tag nuevo revisado y reemplaza sólo `$OPENCLAW_WORKSPACE/skills/career-copilot`. Para retirarlo, elimina exactamente ese directorio instalado. Ninguna operación debe borrar el checkout fuente ni un workspace externo de candidato.

## Alcance y límite de seguridad

El skill instalado debe mantener la misma política portable que el core canónico:

- Los datos de candidato quedan en un workspace privado fuera del checkout fuente y de todo repositorio Git.
- Instalar/descubrir no crea ese workspace, no configura modelo/proveedor/canal/gateway, no abre login ni hace una petición de red.
- El modo externo predeterminado es `draft_only`; cada acción externa requiere autorización humana exacta y vigente.
- Retirar el skill borra sólo la copia de skill del host, no un workspace de candidato.

`.openclaw/skills/career-copilot/SKILL.md` en este checkout es un puntero legacy para lectores. No es un paquete de instalación autocontenido.

## Por qué esta es la ruta documentada

La documentación vigente de skills de OpenClaw especifica raíces de descubrimiento para `skills/` del workspace, `.agents/skills` del proyecto, librería personal, skills gestionados/state y directorios extra. La ruta de workspace anterior mantiene el alcance explícito y no requiere un registry ni instalación global.

El OpenClaw `2026.5.18` instalado no aceptaba el formato más nuevo `openclaw skills install ./skills/career-copilot` (`Invalid skill slug`). Esa limitación no afecta el descubrimiento por directorio documentado, y este proyecto no afirma ese comando como método de instalación.

## Evidencia de lifecycle aislado

Desde este checkout, el lifecycle determinista valida la ruta de descubrimiento de estado gestionado sin tocar el estado real de OpenClaw:

```bash
python3 scripts/openclaw_lifecycle.py
```

Crea rutas desechables de workspace, estado, configuración, home y workspace externo sintético; copia el source canónico a `OPENCLAW_STATE_DIR/skills/career-copilot`; exige que `openclaw skills info`/`check` reporte la copia como `openclaw-managed`, lista y visible; ejecuta la demo sintética desde la copia instalada; la retira; y comprueba que sobrevivió el sentinel del workspace externo. El lifecycle no usa registry, login ClawHub, credencial, proveedor, canal, modelo, configuración Gateway, telemetría, acción de red ni publicación.

## ClawHub no está soportado deliberadamente

La documentación actual de formato de skill de ClawHub declara `MIT-0`. Career Copilot requiere Apache-2.0, por lo que ClawHub no puede ser una ruta de distribución Apache-2.0. Usa en su lugar la instalación de skill de workspace anterior.
