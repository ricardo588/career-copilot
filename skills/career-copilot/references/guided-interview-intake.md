# Guided interview intake

[English](#english) · [Español](#español)

## English

Use this local preview after you receive an interview invitation and before researching the interviewers or drafting a brief. Copy the fictional example below to an appropriate private folder outside Git for real use. The required fields are the confirmed `company`, `stage` and `source`; a listed participant needs both a confirmed name and role. For example, “recruiter email” can be the source while the panel and duration remain unknown. Omit unconfirmed logistics and keep any candidate hypotheses separate.

From the installed skill directory, run the shared example below with Python 3.11 or later. Check `confirmed_logistics` and `unknowns`; `research_status: not_started` and `external_actions: 0` mean no research or external action happened. The command prints a preview and does not save the intake. If the input is rejected, fix the required fields; if a participant is uncertain, leave that person out and verify the invitation. Rerun with the updated private JSON; use [interviewer research](human-path-and-interviewer-research.md) separately only after confirming the participants.

## Español

Usa esta vista previa local cuando recibas una invitación, antes de investigar a las personas o preparar una guía para la entrevista. Para datos reales, copia el ejemplo ficticio a una carpeta privada fuera de Git. Indica `company` (empresa), `stage` (etapa) y `source` (fuente) confirmados. Para incluir a una persona, verifica su nombre y puesto. Por ejemplo, «correo de reclutamiento» puede ser la fuente, aunque sigan sin confirmarse el panel o la duración. Omite la logística que falte y anota aparte las hipótesis.

Desde la carpeta del skill instalado, ejecuta el ejemplo común con Python 3.11 o posterior. Revisa `confirmed_logistics` (datos confirmados) y `unknowns` (incógnitas). `research_status: not_started` y `external_actions: 0` indican que el comando no investigó ni hizo acciones externas. Sólo muestra una vista previa y no la guarda. Si rechaza el archivo, corrige los campos requeridos; si no puedes verificar a una persona, omítela y revisa la invitación. Vuelve a ejecutar con el JSON privado actualizado; usa la [investigación de entrevistadores](human-path-and-interviewer-research.md) por separado, una vez que confirmes las personas.

## Example / Ejemplo

```bash
python3.11 -B scripts/interview_intake.py --input examples/synthetic/interview-intake.json
```

For real use, replace the example path with your chosen private file. / Para datos reales, sustituye la ruta del ejemplo por la de tu archivo privado.
