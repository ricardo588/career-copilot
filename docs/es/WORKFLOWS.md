# Elige tu siguiente paso en Career Copilot

[English](../WORKFLOWS.md) · [Guía paso a paso](USER-GUIDE.md) · [Compatibilidad por host](AGENT-HOSTS.md)

Si empiezas tu búsqueda, sigue la guía para obtener un CV base revisado, una historia confirmada de tu experiencia y un siguiente paso. Usa esta página para retomar una búsqueda o elegir una ruta opcional. No tienes que hacer todo, conectar cuentas ni seguir todas las etapas en orden.

- **En tu asistente:** usa los mensajes de la guía en el host donde instalaste Career Copilot. Hermes Agent, Claude Code, OpenClaw y Codex cuentan con rutas de instalación verificadas con distintos alcances; eso no demuestra que todos los flujos funcionen en cada chat nativo. ChatGPT sólo da orientación: este producto no le da acceso a tu carpeta ni permite guardar en ella. Consulta la página de compatibilidad antes de elegir otro host.
- **En tu terminal:** para los ejemplos, abre el directorio instalado `skills/career-copilot`, conserva tus datos privados en otra carpeta fuera de Git y usa `python3.11` o sustitúyelo por un intérprete que hayas comprobado que corre Python 3.11 o posterior. Estos ejemplos no necesitan un modelo. Guardar archivos localmente no convierte un modelo en la nube en uno local. Empieza con datos ficticios; la terminal o el asistente pueden conservar las salidas privadas en sus registros.
- **Vista previa no es aprobación.** Revisa el cambio exacto y el destino antes de aprobar un guardado. Si el plan ya no coincide, genera otra vista previa en lugar de reusar la aprobación. No desactives los controles de tu host. Consulta [privacidad y permisos](PRIVACY.md) para distinguir un guardado local de un envío o cambio en una cuenta. La presentación vía aliado, el nuevo lector de Gmail, el pendiente de entrevista y la ficha de oferta describen la candidata integrada; no están en la descarga `v0.25.0`.

## Instala, recupera o cambia de versión

Elige una sola [ruta de instalación](INSTALL.md), selecciona una carpeta privada fuera del código y del perfil, y sigue la [preparación de la guía](USER-GUIDE.md). Después de registrar el CV base, verifica qué puede leer Career Copilot y pide que separe lo propuesto, lo confirmado y lo guardado. Para retomar, indica la misma ruta privada; no reinicies la configuración inicial. Importar un CV no equivale a revisarlo. Si no puedes compartirlo, usa el esquema vacío de la guía y no inventes experiencia. Para probar una actualización, sigue la guía del host en un perfil aparte; un [respaldo cifrado verificado](../../skills/career-copilot/references/encrypted-backups.md#español) se restaura en un destino nuevo o vacío, no encima de tu carpeta activa. Volver a una versión anterior no restaura tus datos.

## Decide qué rumbo tomar y prepara tu evidencia

Empieza con un hecho confirmado de tu CV y un puesto que estés considerando. Si todavía no eliges, usa la [exploración de roles](../../skills/career-copilot/references/role-exploration.md); la comparación opcional usa un modelo local compatible de Apple cuando está disponible. ¿No tienes modelo? Anota qué experiencia se puede transferir, qué no sabes y cómo lo comprobarías en cada rumbo. Seleccionar un rumbo muestra un plan; guardarlo es otra acción y al retomar se lee el plan guardado. Si ya tienes una entrevista o vacante, usa el atajo de la guía.

Para [una historia STAR](../../skills/career-copilot/references/guided-story-capture.md) (situación, tarea, acción y resultado), cuenta un resultado real y marca lo que no se midió. Confirmar el borrador no lo agrega al banco de historias: guárdalo por separado y vuelve a consultar el registro. Para mejorar tu CV base, usa las [rutas de legibilidad y evidencia de la guía](USER-GUIDE.md) y, si quieres una copia editable, [exporta el Markdown revisado](../../skills/career-copilot/references/base-cv-docx-export.md) a un DOCX nuevo. Si el formato no se admite o el archivo ya existe, conserva el original, corrige el formato y elige un nombre nuevo. Que el CV sea legible no es una puntuación de compatibilidad ni una garantía para un sistema de seguimiento de candidatos (ATS).

## Encuentra, evalúa y registra oportunidades

Usa las [sugerencias de fuentes](../../skills/career-copilot/references/onboarding-radar-sources.md) para saber dónde buscar. Conserva sólo las fuentes que reconozcas. Puedes traer una vacante manualmente o consultar [bolsas públicas de Greenhouse y Lever](../../skills/career-copilot/references/radar-search.md) que tú elijas. Empieza con la vista previa de las direcciones exactas. El resultado es una foto del momento, no de todo el mercado ni un cambio al tracker. Revisa la fuente y la fecha, luego previsualiza [el registro o la promoción de una vacante](../../skills/career-copilot/references/radar-tracker.md) y vuelve a consultar la fila aprobada en tu CSV privado. Un resultado vacío no significa que se cerró una vacante. [Programar el Radar](../../skills/career-copilot/references/radar-schedule.md) es aparte y viene apagado; revisa el reporte y usa el comando de pausa si no quieres más consultas.

Para una vacante concreta, compara sus requisitos con lo que puedes verificar en la [revisión de requisitos y evidencia](../../skills/career-copilot/references/requirement-matrix-and-cv-review.md). Registra el siguiente paso sólo después de comprobar la fila y la fecha exactas. Si un requisito no está respaldado, márcalo como incógnita o brecha en lugar de convertir experiencia parecida en un logro. Una [vista previa de práctica](../../skills/career-copilot/references/practice-evidence.md) puede convertir una brecha de una muestra revisada en un ejercicio corto; no mide demanda, califica el resultado ni guarda evidencia profesional.

Si ya tienes una exportación privada de vacantes, la [guía de adquisición y acciones](../../skills/career-copilot/references/acquisition-and-actions.es.md) distingue una lista corta desde un archivo local, una lectura pública y un cambio al tracker. El [selector de proveedores](../../skills/career-copilot/references/provider-selection.md#español) propone rutas, no consulta fuentes. Revisa la fuente y el alcance exactos antes de permitir una lectura pública. Si no hay una fuente compatible, trae una vacante manualmente.

## Trabaja tus empresas objetivo y haz la revisión semanal

En tu registro privado, separa la empresa que prefieres, la evidencia pública con fecha y cualquier contacto conocido. Ejemplo: «Quiero explorar Acme» es una preferencia; «su bolsa lista un puesto de programas» necesita fuente y fecha. Usa el [registro de empresas](../../skills/career-copilot/references/target-companies.md) para guardar la empresa elegida, revisar por separado la vigencia de señales y contactos, o archivarla sin borrar el historial. Si no se conoce al cliente final, déjalo como desconocido o confidencial. Nada de esto autoriza contacto.

Para la [revisión semanal](../../skills/career-copilot/references/weekly-campaign.md), usa el CSV de seguimiento, el registro de empresas y un JSON de actividad aparte. Un borrador, un intento y un resultado son cosas distintas; un resultado verificado lleva una referencia breve de evidencia. Busca en el reporte acciones vencidas, esperas y cambios que quieras probar. Si todavía no usas el registro de empresas, anota las mismas categorías en una nota privada; eso no guarda datos en el producto. Si manejas una exportación de Hunter aparte, el [diagnóstico y el expediente por oportunidad](../../skills/career-copilot/references/hunter-process-review.md#español) usan una copia y un mapeo que tú eliges, no una hoja en vivo. Guarda los resultados en rutas privadas nuevas, no encima del tracker.

## Investiga personas y decide si quieres contactar

Usa [Human Path](../../skills/career-copilot/references/human-path-and-interviewer-research.md) (una ruta de contacto humano) para anotar qué sabes de la organización o de una persona, con fuente, fecha y lo que aún falta verificar. La [revisión de una exportación de contactos de LinkedIn](../../skills/career-copilot/references/linkedin-human-path-import.md#español) es opcional y sólo lee la exportación privada y la vacante que indiques. Una coincidencia de nombre o relación inferida es una pista, no permiso ni identidad confirmada. Si no hay coincidencia, continúa sin contacto.

Si conoces a un aliado apropiado en la empresa y ya tienes registrada la vacante, prepara el [borrador local de presentación](../../skills/career-copilot/references/ally-introductions.md), revisa la persona, oportunidad y texto exactos y aprueba su guardado local sólo si quieres conservarlo. Pide tú la presentación. Registra que ocurrió hasta que puedas confirmar que los pusieron en contacto; un ofrecimiento de ayuda no cuenta. Vuelve a abrir el historial por ID. Ni el borrador ni la presentación cambian el estado de postulación. Si no tienes un aliado adecuado, usa la ruta normal de postulación.

## Prepara una entrevista, reunión o evaluación

Empieza por [registrar los datos de la entrevista](../../skills/career-copilot/references/guided-interview-intake.md#español): empresa, etapa y fuente confirmadas. Comprueba participantes, horario y logística sin rellenar huecos. Usa las preguntas pendientes para prepararte y arma un [breve de reunión](../../skills/career-copilot/references/relationships-and-debriefs.md#español) o de [evaluación](../../skills/career-copilot/references/assessment-prep.md#español) con instrucciones conocidas y evidencia confirmada. Un breve no contacta, investiga ni agenda a nadie por sí solo. El [simulacro por terminal](../../skills/career-copilot/references/interview-rehearsal-prototype.md) compara dos respuestas de práctica antes de la entrevista; no ayuda durante la entrevista, no guarda las respuestas ni verifica lo que afirmas.

Después, separa hechos, impresiones y compromisos en el debrief (revisión posterior). Si una pregunta **que te hicieron a ti** reveló una falta de evidencia, usa [pendiente STAR](../../skills/career-copilot/references/debrief-star.md). Revisa y guarda sólo esa pregunta, y vuelve a abrirla en otra sesión. Enlaza una historia confirmada, crea una con confirmación separada o cierra sin historia. La pregunta pendiente no es evidencia y para retomarla no necesitas el debrief original.

## Revisa un perfil público o una oferta sin publicar ni decidir

Para [revisar tu perfil de LinkedIn](../../skills/career-copilot/references/linkedin-profile-review.md), elige titular, Acerca de o una experiencia. Usa sólo texto que apruebes para uso público, no el CV privado. Para revisar otra sección, empieza de nuevo. El [prototipo de titular](../../skills/career-copilot/references/linkedin-headline-review-prototype.md) muestra un borrador; si no hay respaldo para editar, conserva el actual. Lo que aparece en la terminal no cambia tu perfil.

Para una oferta, usa el [registro privado de negociación](../../skills/career-copilot/references/offers-and-negotiation.md) y la [ficha de decisión](USER-GUIDE.md#712-revisa-una-oferta-antes-de-decidir). Separa lo que confirmó la empresa, lo que no sabes y tus prioridades. Por ejemplo, pueden haberte confirmado «dos días en oficina» aunque no sepas cuánto viajarías. Anota la pregunta y vuelve a generar la ficha tras verificar la respuesta. Mantén aparte los borradores de negociación. La ficha no guarda, puntúa, acepta, rechaza ni firma nada.

## Registra hitos y revisa resultados sin inferirlos

Usa el [cierre factual](../../skills/career-copilot/references/factual-close.md) para previsualizar y aprobar un registro local de oferta recibida, oferta aceptada, fecha prevista de inicio o ingreso efectivo. Usa el ID exacto, fecha y referencia privada, no las condiciones de la oferta. Vuelve a consultar la vista histórica; corrige con una revisión nueva. Una fecha prevista no significa que ya empezaste y este registro no cambia el tracker ni el historial de conversiones.

Usa los [eventos confirmados](../../skills/career-copilot/references/confirmed-events.md) y el [reporte experimental de conversiones](../../skills/career-copilot/references/conversion-report.md) con un historial de eventos revisado aparte, no con los estados actuales del tracker. Un evento ausente no es un fracaso. Revisa el grupo de entrada y el plazo de observación; con evidencia incompleta puede haber conteos observados sin una tasa. Revisa el historial o su cobertura antes de calcular otra vez. Los comandos no modifican el tracker ni el reporte semanal.

## Conecta cuentas sólo para un propósito concreto

La [guía de integraciones opcionales](USER-GUIDE.md) tiene pasos para Gmail, Obsidian y Google Sheets. Déjalos apagados para el recorrido básico. Para el nuevo [flujo de Gmail por reglas](../../skills/career-copilot/references/gmail-inbox.md), primero revisa el plan sin red y luego, si tú eliges, autoriza una cuenta por separado y sólo para lectura. Revisa alertas o cambios de entrevista confirmada sin red y aprueba sólo los cambios que quieras en tu CSV local. Gmail no cambia; marcar como leído es otra operación y se bloquea en `draft_only`. Si falla la cuenta o su permiso, detente en lugar de sustituir otra cuenta. Una nota manual y el CSV local bastan si no conectas nada. Para cambios en Sheets u Obsidian, sigue las [reglas de plan exacto y verificación posterior](ADAPTERS.md); configurar una cuenta o revisar un borrador no es aprobar un cambio.

## Prueba estos ejemplos ficticios antes de usar datos privados

Para un recorrido ficticio completo, usa la [demostración](DEMO.md) o el [piloto de Gmail sin red](../../skills/career-copilot/references/gmail-inbox-pilot.md). Ninguno verifica el acceso a una cuenta real. O ejecuta uno de estos ejemplos cortos a la vez desde la carpeta del skill. No consultan cuentas ni guardan cambios:

```sh
python3.11 -B scripts/interview_intake.py --input examples/synthetic/interview-intake.json
python3.11 -B scripts/practice_evidence.py --lang es < examples/synthetic/practice-evidence.json
python3.11 -B scripts/confirmed_events.py --lang es < examples/synthetic/confirmed-events.json
python3.11 -B scripts/conversion_report.py --lang es --start 2026-10-01 --end 2026-10-10 --cutoff 2026-12-15 < examples/synthetic/conversion-report.json
python3.11 -B scripts/linkedin_headline_review.py --lang es < examples/synthetic/linkedin-headline.es.json
python3.11 -B scripts/pipeline.py --offer-negotiation examples/synthetic/offer-decision.json --offer-decision es
```

Busca `research_status: not_started` al registrar una entrevista, una muestra de tres vacantes con práctica `pending_review`, eventos y conteos observados en vez de deducciones del tracker, y una ficha de oferta con datos pendientes. El ejemplo del titular en español devuelve `draft` (borrador) y el de inglés devuelve `keep_current` (conservar el actual). Ninguno cambia LinkedIn. Si no encuentras un ejemplo en tu instalación, comprueba qué versión tienes. No sustituyas el ejemplo por cualquier archivo privado sólo para que corra.
