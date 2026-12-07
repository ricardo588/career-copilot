# Practice evidence / Una brecha, una práctica, una evidencia

Manual terminal prototype. From `skills/career-copilot/` run the synthetic example in your preferred language:

```bash
python3 -B scripts/practice_evidence.py --lang en < examples/synthetic/practice-evidence.json
python3 -B scripts/practice_evidence.py --lang es < examples/synthetic/practice-evidence.json
```

## Procedure / Procedimiento

1. **EN:** In a private workspace outside Git and the installation, prepare UTF-8 JSON like the example. Include each target opening you actually reviewed, once, with a stable ID and a source label or link you can recognize. Include only relevant requirement excerpts you observed. Use the same lowercase ASCII key for variants you deliberately grouped. Leave `requirements` empty for a reviewed vacancy in which you observed none of the tracked requirements. Do not include unreviewed vacancies. **ES:** En un espacio privado fuera de Git y de la instalación, prepara un JSON UTF-8 como el ejemplo. Incluye cada vacante objetivo que sí revisaste una sola vez con su ID y una referencia que puedas reconocer. Incluye sólo extractos de requisitos observados. Usa la misma clave ASCII en minúsculas para variantes que agrupaste deliberadamente. Deja `requirements` vacío si no observaste ninguno de los requisitos seguidos. No incluyas vacantes sin revisar.
2. **EN:** Start without `practice`. `sample_size` is the denominator; each `count` is the number of distinct supplied IDs where that key was recorded. Consult the sources and consider your sample before deciding. Explicitly choose `confirmed_gap`, `missing_evidence`, `evidenced`, or `unassessed` per observed key. An omitted assessment is `unassessed`. **ES:** Empieza sin `practice`. `sample_size` es el denominador; cada `count` cuenta IDs distintos donde registraste esa clave. Consulta las fuentes antes de decidir. Marca la clave como brecha confirmada (`confirmed_gap`), evidencia faltante (`missing_evidence`), con evidencia (`evidenced`) o sin evaluar (`unassessed`). Omitir la evaluación equivale a `unassessed`.
3. **EN:** To preview a plan, include `practice` with one explicitly confirmed gap, one exercise, an expected artifact/demonstration and a valid calendar date (`YYYY-MM-DD`). `pending_review` means no evidence was produced or approved. **ES:** Para previsualizar el plan, añade `practice` con una sola brecha confirmada, una práctica, un entregable o demostración y la fecha de revisión (`YYYY-MM-DD`). `pending_review` no produce ni aprueba evidencia.

**Your own sample / Tu propia muestra:** Replace the path below with your private JSON file, outside Git. Use `--lang en` for English. / Reemplaza la ruta por la de tu archivo JSON privado, fuera de Git. Usa `--lang es` para español.

```bash
python3 -B scripts/practice_evidence.py --lang es < "/path/to/private-sample.json"
```

- `confirmed_gap`: you confirm there is a skill to develop. / Confirmas que hay una habilidad por desarrollar.
- `missing_evidence`: you don't have support at hand; that doesn't establish a gap. / No tienes evidencia a la mano; eso no establece una brecha.
- `evidenced`: you've reviewed evidence that supports the requirement. / Revisaste evidencia que respalda el requisito.
- `unassessed`: you haven't made a determination. / Todavía no lo has determinado.

This command reads JSON from stdin and displays JSON on stdout. Its status keys stay stable across locales. It supports 1–50 vacancies, at most 30 tracked keys per vacancy and up to 100,000 UTF-8 bytes per request. It rejects duplicate input keys and case-insensitive duplicate vacancy IDs. You must reconcile reposts that have different IDs, group synonyms, and confirm statuses yourself. Counts describe only this sample, not market demand, proficiency, priority, or causation. The command does not fetch sources, read CVs or trackers, call a model, store plans, grade an artifact, modify career history, recommend courses, or send anything. A course completion is training, not professional experience. Treat stdout as private: it includes the excerpts and labels you supplied, and the terminal may retain them.

Lee JSON por stdin y lo muestra por stdout; las claves no se traducen. Admite entre 1 y 50 vacantes, hasta 30 requisitos por vacante y 100,000 bytes por solicitud. Rechaza claves duplicadas e IDs de vacante repetidos aunque cambien mayúsculas. Si dos IDs representan la misma vacante, concílialos tú; tú también agrupas variantes y confirmas los estados. El conteo sólo describe la muestra: no mide el mercado, dominio, prioridad ni causalidad. No consulta fuentes, lee CVs o trackers, usa modelos, guarda planes, evalúa entregables, modifica el historial, recomienda cursos ni envía información. Terminar un curso es formación, no experiencia profesional. Trata stdout como privado: contiene los extractos y etiquetas ingresados y la terminal puede conservarlos.
