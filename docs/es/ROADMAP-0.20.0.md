# Career Copilot 0.20.0 — checklist de preparación

English version: [docs/ROADMAP-0.20.0.md](../ROADMAP-0.20.0.md).

Esta versión del núcleo agrega un checklist bilingüe de solo lectura para un espacio de trabajo privado. Distingue qué está listo, qué falta, qué no se pudo verificar y qué no aplica, y recomienda un solo siguiente paso.

Desde la carpeta local `skills/career-copilot`:

```bash
python3 -B scripts/onboarding.py --workspace "$WORKSPACE" readiness --lang es
# Si aún no elegiste un espacio de trabajo:
python3 -B scripts/readiness.py --lang es
```

- Un CV registrado no equivale a un CV revisado. La confirmación de revisión aplica sólo a la consulta actual y no se guarda. El checklist muestra conteos de historias, no sus textos.
- Con `--goal vacancy` o `--goal interview`, una persona con CV revisado puede ir directamente a su vacante o entrevista sin completar primero el banco de historias ni conectar servicios.
- El reporte revisa configuración y destinos locales, separa instalación, habilitación y disponibilidad en el host, y no comprueba acceso a integraciones opcionales configuradas. No modifica archivos ni se conecta a servicios.
- No cambia el estado de ChatGPT como guía, las versiones fijadas en marketplaces, la política de acciones externas ni los datos del espacio de trabajo.

Consulta la [referencia del checklist](../../skills/career-copilot/references/onboarding.md#read-only-readiness-checklist) para ver opciones y límites.