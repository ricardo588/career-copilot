# Career Copilot 0.22.0 — revisión local de legibilidad del CV

English version: [docs/ROADMAP-0.22.0.md](../ROADMAP-0.22.0.md).

Esta versión agrega una revisión bilingüe de legibilidad para un CV autorizado dentro de tu espacio privado. Ejecútala desde `skills/career-copilot` sin aportar una vacante ni matriz de requisitos:

```bash
python3 -B scripts/cv_format.py --workspace "$WORKSPACE" --cv cv-final.docx --lang es
```

El reporte distingue los encabezados reconocidos en orden de extracción, el formato observado en DOCX, las señales heurísticas y lo que no pudo verificar. Admite Markdown, texto plano, DOCX y PDF mediante `pdftotext` o `pypdf` local. No ejecuta OCR, reproduce partes del CV, modifica el original, sube el archivo ni da una puntuación ATS. Puedes guardar un nuevo reporte JSON en tu espacio privado.

Consulta la [guía de usuario](USER-GUIDE.md) y la [referencia técnica](../../skills/career-copilot/references/requirement-matrix-and-cv-review.md#standalone-local-format-check). La revisión contra una vacante sigue siendo un flujo separado. Esta versión no actualiza ChatGPT, marketplaces ni perfiles privados.