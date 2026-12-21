# Career Copilot 0.25.0 — Piloto de bandeja, hitos confirmados y reporte de conversiones

Versión en inglés: [docs/ROADMAP-0.25.0.md](../ROADMAP-0.25.0.md).

[Release v0.25.0 en GitHub](https://github.com/ricardo588/career-copilot/releases/tag/v0.25.0). El ZIP de Codex Desktop sigue como vista previa: se probó el CLI incluido en la app, pero no se verificó la instalación gráfica con este ZIP.

- **Reporte de conversiones (#63, experimental).** Ejecuta el [reporte local y de solo lectura por terminal](../../skills/career-copilot/references/conversion-report.md) con eventos confirmados de la búsqueda. Cuenta postulaciones, entrevistas y ofertas por cohortes con fechas explícitas y sólo muestra tasas si se resolvieron la cobertura y los resultados. Si una confirmación posterior cambia el inventario conocido de postulaciones, conserva los conteos observados y oculta las tasas hasta volver a revisar la cobertura.
- **Exploración de roles en el dispositivo (macOS).** El modelo opcional de Apple se ejecuta a través de `/usr/bin/fm` con un entorno vacío explícito, en lugar de heredar variables de Career Copilot. Sólo se pasan por entrada estándar los fragmentos aprobados para la exploración de roles. Esto no añade un sandbox ni habilita inferencia en la nube. La ruta manual no cambia.

- **Piloto de bandeja de empleo (solo datos ficticios).** La [bandeja sin conexión](../../skills/career-copilot/references/gmail-inbox-pilot.md) muestra coincidencias, cambios propuestos en el tracker y acciones solicitadas al candidato. No se conecta a Gmail; los cambios en el tracker requieren revisar y aprobar por separado el plan local.
- **Cierre factual de la búsqueda (OP-09).** El [historial complementario local](../../skills/career-copilot/references/factual-close.md) distingue recepción, aceptación confirmada e ingreso efectivo, sin inferir etapas ni cerrar otras oportunidades.

El reporte de conversiones no migra el registro de eventos ni escribe en el tracker o la revisión semanal. Sigue vigente la [guía de respaldo y reversión antes del primer guardado del Radar](ROADMAP-0.24.0.md#actualizar-y-volver-a-la-versión-anterior). La candidata no incluye conexión a un buzón real, actualizaciones de marketplaces ni soporte para nuevos hosts.