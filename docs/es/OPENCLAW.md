# Evidencia local de skill OpenClaw

English version: [docs/OPENCLAW.md](../OPENCLAW.md).

## Paquete canónico

`skills/career-copilot/` es el único source canónico instalable para OpenClaw. Contiene `SKILL.md`, scripts, referencias, plantillas y ejemplos sintéticos. No hay un árbol copiado de scripts específico para OpenClaw. `.openclaw/skills/career-copilot/SKILL.md` se conserva sólo como puntero legacy para lectores del checkout; no es un paquete de instalación autocontenido.

## Lifecycle aislado de skill gestionado

Ejecuta el lifecycle sólo desde este checkout:

```bash
python3 scripts/openclaw_lifecycle.py
```

El script usa workspace, state directory, config path, home y workspace privado externo sintético desechables. Copia el source canónico al root gestionado configurado, `<state-dir>/skills/career-copilot`, sin tocar el estado real de OpenClaw. Ese es el root local de descubrimiento de skills gestionados documentado por OpenClaw.

Después, el lifecycle exige que `openclaw skills info` reporte la copia como `openclaw-managed` y visible al modelo, y que `openclaw skills check` la reporte lista y visible. Ejecuta el demo sintético desde la copia instalada, requiriendo cero acciones externas y cero ejecución de red. Finalmente elimina la copia gestionada desechable, exige que el host la reporte ausente y verifica que sobrevivió el sentinel del workspace privado externo sintético.

OpenClaw `2026.5.18` aún rechaza el formato más nuevo de instalador por CLI `openclaw skills install ./skills/career-copilot` con `Invalid skill slug`. Esa limitación no bloquea el lifecycle de skill gestionado: el host instalado descubre su root de estado `skills/` configurado. Por tanto, el source queda `executable_verified` para esta ruta local gestionada, no para admisión de ClawHub ni para el instalador CLI nuevo.

No se usa ni agrega metadata de ClawHub, login, telemetría, configuración de gateway, canal, modelo, credencial, red ni publicación.
