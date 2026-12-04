# Career Copilot 0.23.0 — Flujos privados de carrera

English version: [docs/ROADMAP-0.23.0.md](../ROADMAP-0.23.0.md).

## Novedades desde v0.22.0

- **Revisa una sección de LinkedIn en local (#55).** Revisa el Titular, «Acerca de» o las viñetas de un puesto histórico, en español o inglés. La herramienta usa sólo las frases exactas que confirmas y apruebas para compartir, muestra su fuente declarada y te permite conservar el texto, aceptar la propuesta para copiarla manualmente o descartarla. No inicia sesión en LinkedIn, verifica los hechos por su cuenta, guarda el borrador ni modifica el perfil.
- **Explora roles y retoma un plan (#52).** Contrasta posibles roles con la evidencia que aportes y continúa un plan inicial local. Una posibilidad profesional no es una afirmación sobre tus cualificaciones.
- **Exporta un CV base revisado a DOCX (#53).** Crea una copia local y editable de tu CV aprobado en Markdown tras confirmarlo explícitamente. No sobrescribe el original ni otro archivo, no envía el CV ni lo califica para ATS.
- **Ensaya una pregunta conductual (#54, experimental).** Responde, atiende una repregunta e inténtalo de nuevo. La herramienta compara los fragmentos exactos que marcas en ambos intentos; no califica las respuestas ni juzga su veracidad o pertinencia. El prototipo no se evaluó con una persona.
- **Guías de usuario actualizadas en español e inglés (#51).** Instrucciones más claras para revisar el CV base y preparar evidencia para los flujos de carrera.

## Prueba la revisión del perfil

Desde la carpeta `skills/career-copilot` de la versión descargada:

```bash
python3 -B scripts/linkedin_profile_review.py --section headline --lang es
```

Cambia `headline` por `about` o `experience` para revisar otra sección. Usa una terminal privada: el historial de pantalla puede conservar lo que escribes y ves. Consulta la [guía de usuario](USER-GUIDE.md) y la [referencia del flujo](../../skills/career-copilot/references/linkedin-profile-review.md).

Esta publicación corresponde al núcleo en GitHub. No actualiza versiones fijadas por separado en marketplaces o catálogos, instalaciones privadas ni el piloto de ChatGPT.
