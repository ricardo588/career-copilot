# Assessment prep

[Scope & steps](#scope) · [Español](#español)

## Scope

Prepare private presentation, case or assessment materials without sending anything externally or scoring protected attributes.

Start with the instructions you received and an example you can support. If review rules or permitted aids are unclear, record the question instead of guessing. Start with the fictional example below, using Python 3.11 or later from the installed skill directory. The default output is JSON containing a Markdown brief; the renderer doesn't create a file. For your own copy, pass your private JSON in place of the example. If you choose to save the brief with `--assessment-prep-md`, inspect the exact destination first: the command can replace an existing file at that path. Keep it outside Git and the installation. If the command rejects the input, check its path or use a private note with the sections below and rerun after clarifying the instructions.

## Run

```bash
python3.11 -B scripts/pipeline.py --assessment-prep examples/synthetic/assessment-prep.json
```

## Output contract

The private markdown brief must keep these sections separate:

- known instructions;
- assumptions;
- open questions;
- suggested structure;
- rehearsal plan;
- technical and logistics checks;
- psychometric guidance, when relevant;
- declared accommodations and constraints, when relevant;
- risks;
- next steps.

The suggested structure should cover, as appropriate:

- problem;
- evidence;
- options;
- recommendation;
- risks;
- next steps.

## Guardrails

- Rehearsal is timeboxed and includes technical and logistics checks before the assessment.
- Psychometric guidance explains format, timing, allowed aids and accommodation steps.
- Never coach falsification, hidden identity or condition masking.
- Do not invent validity, pass-rate or hiring statistics without a source.
- Candidate-declared accommodations stay separate from scoring and are never used as inference targets.
- Protected attributes are not scored, inferred or converted into prep hypotheses.

## Synthetic verification

- `examples/synthetic/assessment-prep.json`

Use only synthetic fixtures or candidate-approved private notes.

## Español

Usa esta guía privada para preparar un caso, una presentación o una evaluación antes de que ocurra. Parte de las instrucciones que recibiste y de un ejemplo que puedas respaldar. Si no sabes cuánto dura o si permiten calculadora, deja la pregunta abierta. No confundas una hipótesis con una instrucción confirmada.

1. Desde la carpeta del skill instalado, usa Python 3.11 o posterior y ejecuta el [ejemplo ficticio](#run). Para tu caso, cambia la ruta del ejemplo por la de tu JSON privado.
2. Revisa el Markdown dentro del JSON. Debe separar instrucciones, supuestos, preguntas, estructura sugerida, ensayo, logística, riesgos y siguiente paso. En un caso, presenta problema, evidencia, opciones, recomendación y riesgos. En una evaluación psicométrica, revisa formato, tiempo, ayudas permitidas y cómo pedir adaptaciones. Mantén aparte las restricciones o adaptaciones que declares: no se usan para inferir ni puntuar atributos protegidos. No inventes estadísticas, hechos o logros ni uses la guía para ocultar condiciones o falsear información.
3. La vista no guarda ni envía nada. Si tú decides guardar la guía con `--assessment-prep-md`, verifica la ruta exacta y elige un archivo privado nuevo fuera de Git y de la instalación: un archivo existente en esa ruta puede reemplazarse. Si el comando rechaza la entrada, corrige su ruta o formato, o usa una nota privada con las mismas secciones. Vuelve a ejecutar cuando aclares los datos y ensaya con un límite de tiempo.
