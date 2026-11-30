# Evidencia local de skill OpenClaw

English version: [docs/OPENCLAW.md](../OPENCLAW.md).

## Paquete canónico

`skills/career-copilot/` es el único source canónico instalable para OpenClaw. Contiene `SKILL.md`, scripts, referencias, plantillas y ejemplos sintéticos. No hay un árbol copiado de scripts específico para OpenClaw. `.openclaw/skills/career-copilot/SKILL.md` se conserva sólo como puntero legacy para lectores del checkout; no es un paquete de instalación autocontenido.

## Probe de lifecycle aislado

Ejecuta el probe de capacidad sólo desde este checkout:

```bash
python3 scripts/openclaw_lifecycle.py
```

El script usa workspace, state directory, config path y workspace privado externo sintético desechables. Después prueba directamente en ese estado desechable la forma de source local relativa documentada: `openclaw skills install ./skills/career-copilot`. Un rechazo a nivel de parser demuestra que este CLI instalado no puede ejecutar un lifecycle de source local; no justifica intentar un registry, gateway, login, search, publish ni fallback de red.

En esta máquina, OpenClaw `2026.5.18` rechaza el source local documentado con `Invalid skill slug: ./skills/career-copilot`. Por tanto, el lifecycle de source local requerido no puede ejecutarse de forma segura con esta versión instalada. El probe confirma que no se creó un skill, preserva su workspace privado externo sintético y no deja state/config/workspace temporal después de limpiar.

OpenClaw permanece `package_compatible_pending`. Esto no se sustituye con una prueba de copia de filesystem. No se agregaron metadatos ClawHub, login, telemetría, configuración de gateway, canal, modelo, credencial, red ni publicación.
