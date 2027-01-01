# Career Copilot — Guía paso a paso

[English version](../USER-GUIDE.md) · [Elige tu siguiente paso](WORKFLOWS.md) · [Solicita una mejora](#solicita-una-mejora) · [Radar](#radar-paso-a-paso) · [Operación semanal](#opera-tu-búsqueda-semana-a-semana) · [Más funciones](#qué-más-puedes-hacer-en-career-copilot)

Usa esta guía con la [última versión estable](https://github.com/ricardo588/career-copilot/releases/latest). Si tu host instaló un paquete que se versiona por separado, verifica qué versión cargó antes de actualizar. La publicación en GitHub no actualiza catálogos ni perfiles existentes.

## Empieza con tu propia historia profesional

Te mandan una vacante que sí te interesa. Al leerla, recuerdas un proyecto que encaja, pero tu CV no lo cuenta y no tienes a la mano los detalles para explicarlo en entrevista. Career Copilot te ayuda a ordenar lo que ya hiciste, revisar qué puedes sostener y convertirlo en materiales que sí puedas usar. No decide por ti ni promete entrevistas u ofertas.

**Tu primer resultado: un CV base que puedas defender y una historia STAR de tu experiencia real.** STAR significa Situación, Tarea, Acción y Resultado. No necesitas tener Gmail, Obsidian o Google Sheets conectados. Tampoco necesitas empezar con una demostración: vas a trabajar con tu historia, en privado y a tu ritmo.

- **Si vas a empezar tu búsqueda:** elige e instala un host, prepara tu carpeta privada y haz el onboarding para revisar o crear tu CV base. Después redacta y revisa tu primera STAR antes de buscar activamente.
- **Si ya tienes una vacante o entrevista:** no necesitas un banco completo de historias para empezar. Establece primero tu CV base y usa una experiencia confirmada para revisar esa oportunidad o preparar la conversación. Puedes [saltar al atajo para una vacante o entrevista](#atajo-ya-tengo-una-vacante-o-entrevista).
- **Si nunca has instalado un asistente:** elige una sola ruta en el paso 2. Si no tienes un host y te interesa una ruta dedicada, empieza por la guía de Hermes; sus requisitos y comandos están en la guía oficial, no necesitas aprender cuatro instalaciones.

---

## 1. Entender qué hace Career Copilot — y qué no hace

**Lo que puedes esperar.** Career Copilot puede ayudarte a organizar una búsqueda laboral como un proceso: convertir información que ya tienes en una base reutilizable, contrastar una vacante contra tus criterios, preparar materiales y conservar el contexto de tus decisiones. En lugar de empezar con una hoja en blanco cada vez, puedes construir una historia profesional que se vuelve más útil con cada ciclo.

**Cómo te ayuda en la práctica.**

- Convierte logros, responsabilidades y resultados que tú confirmas en evidencia reutilizable para CV, entrevistas, mensajes y evaluaciones.
- Señala qué parece un hecho, qué es una inferencia y qué falta confirmar; no rellena los huecos para hacer una historia “más bonita”.
- Te permite comparar oportunidades con tus propios criterios, no sólo con palabras clave o entusiasmo momentáneo.
- Produce análisis, propuestas, tracker privado y borradores que puedes revisar antes de hacer nada fuera de tu entorno.
- Te ayuda a recuperar el hilo: qué se evaluó, por qué se priorizó una vacante, qué historia puede servir para una entrevista y qué duda quedó abierta.

**Lo que conserva en tus manos.**

- Career Copilot no garantiza ofertas, entrevistas, respuestas ni un resultado concreto del mercado laboral.
- No sustituye tu juicio, tu verificación de fuentes ni la conversación humana con un recruiter, hiring manager o contacto.
- Su modo seguro predeterminado es `draft_only`: no envía mensajes, no aplica a vacantes, no publica, no contacta a personas y no modifica servicios externos automáticamente.
- Una investigación, un borrador o una integración nunca equivalen a autorización para actuar. Si una ruta llegara a permitir una acción externa, requiere autorización humana explícita, vigente y específica para ese destino, contenido y operación.

**Resultado esperado.** Al terminar esta parte, sabes que no estás entregando el control de tu carrera: estás construyendo un sistema privado que te permite decidir con mejor información y menos prisa.

---

## 2. Elige tu host

El host es el entorno de agentes donde usarás Career Copilot. Si tu agente puede instalar skills, empieza con el [prompt de instalación por defecto](INSTALL.md#método-por-defecto-instala-con-un-prompt). Si no, elige **un solo** [método alternativo](INSTALL.md#métodos-alternativos-de-instalación). Hermes Agent es una opción si quieres un perfil dedicado. [Compara las rutas y sus límites](AGENT-HOSTS.md) si necesitas saber qué se comprobó en cada host. ChatGPT fuera de Codex es sólo una guía conversacional: no instala el skill ni accede a tu carpeta local.

## 3. Instala y comprueba que se cargó

El [contrato de capacidades por host](../../contracts/host-capabilities.json) distingue rutas verificadas, vistas previas y sólo orientación. Para los comandos, abre la carpeta instalada `skills/career-copilot` y ejecuta `python3.11 --version`. Si usas otro ejecutable, verifica que sea Python 3.11 o posterior y sustitúyelo de forma consistente. Para comandos que lo requieran, asigna a `WORKSPACE` la ruta de la carpeta privada de la sección 4.

Ya sea con el prompt o con un método manual, comprueba que el host reconoce `career-copilot` en la revisión esperada antes de dar acceso a información personal. Si no lo detecta, abre una sesión en el perfil correcto y sigue la [solución de problemas](TROUBLESHOOTING.md) o la verificación de tu propia guía de host. Una vez verificado, continúa aquí. No mezcles comandos de distintos hosts.

## 4. Prepara tu carpeta privada

Consulta la [política de privacidad](PRIVACY.md) para más detalles sobre almacenamiento, tratamiento y respuesta a incidentes.

**Propósito.** Darle a tu búsqueda un hogar privado y estable, separado del software que la acompaña.

Piensa en tres espacios distintos. Separarlos es una de las decisiones más valiosas de todo el proceso:

### A. Lo privado: tu workspace profesional

Aquí puede vivir la información que necesitas para que el proceso te conozca con precisión:

- perfil profesional, reglas y preferencias de búsqueda;
- tracker de oportunidades y estados confirmados;
- historias STAR, evidencia de logros y contexto de experiencia;
- briefs de entrevistas, investigación, relaciones, debriefs y checkpoints;
- respaldos privados y rutas locales a tus documentos.

El workspace debe estar fuera del checkout de Career Copilot, fuera de la carpeta/perfil del host y fuera de cualquier repositorio Git. No se debe convertir en una carpeta pública “por comodidad”.

### B. Lo distribuible o público: el producto, no tu carrera

Esto puede existir en el repositorio, documentación pública o releases porque no contiene tu identidad ni tu proceso:

- código, scripts deterministas y tests;
- plantillas vacías y ejemplos sintéticos;
- documentación de instalación, privacidad, límites y hosts;
- contratos de compatibilidad y notas de release;
- referencias públicas a fuentes o vacantes, siempre que no incluyan tus datos privados ni revelen decisiones personales.

Una vacante publicada puede ser una fuente pública; tu evaluación de encaje, tu estrategia, tus notas, tus contactos, tu compensación y el estado real de tu proceso siguen siendo privados. Un CV que tú decidas enviar a un reclutador es un documento compartido con un destinatario específico, no material público ni algo que deba entrar al repositorio.

### C. Lo que nunca debe entrar al repositorio ni a una guía pública

- CV completo o texto extraído de él;
- correos, cuerpos de mensajes, contactos, conversaciones y datos de recruiters;
- tracker real, IDs de cuentas, URLs privadas o datos de aplicación;
- compensación, ubicaciones sensibles, documentos de identidad o información financiera;
- contraseñas, tokens, API keys, códigos OAuth y cualquier credencial;
- datos de otras personas que no sea necesario conservar para tu proceso privado.

### Primeros pasos prácticos

1. Elige una ubicación privada y fácil de respaldar, por ejemplo `~/Documents/CareerCopilot`, sólo si esa ubicación no está dentro de Git, el paquete ni el perfil del host.
2. Crea o inicializa esa carpeta mediante la ruta del host elegido.
3. Confirma que entiendes qué archivos quedarán ahí y cómo los respaldarás.
4. No copies documentos privados al repositorio, aunque estés preparando un issue, una captura de pantalla, una demostración o una contribución técnica.

**Resultado esperado.** Tienes un espacio que te pertenece, que puede crecer con tu búsqueda y que no depende de dejar información sensible dentro del software distribuible.

---

## 5. Revisa o crea tu CV base

El **CV base es el contexto de partida para recibir recomendaciones personalizadas**. No tienes que subir tu CV anterior ni tener un PDF perfecto. Sí necesitas llegar a un documento que tú hayas revisado y que describa tu experiencia real. Puedes empezar el onboarding sin CV; si no tienes uno o no quieres dar acceso al anterior, tu primera tarea es **crear uno nuevo con la información que sí decidas proporcionar**. Sin esa base, puedes preparar la instalación y ordenar tus notas, pero no pases a una evaluación personalizada como si el asistente conociera tu trayectoria.

**Antes de dar acceso a un archivo:** que el CV esté guardado en tu equipo no significa que su texto se procese sólo ahí. La extracción puede ser local, pero el proveedor de modelo de tu host puede procesar ese texto si no usas un modelo local verificado. Si no aceptas ese tratamiento para un dato, no lo compartas con el asistente; puedes redactar tu CV base por tu cuenta y preparar una versión con sólo lo necesario. No necesitas aportar domicilio completo, identificaciones, datos de terceros ni detalles confidenciales de tu empresa para dar contexto profesional.

### Copia este mensaje para empezar o retomar

Después de crear tu carpeta privada y abrir una sesión que pueda usar Career Copilot:

> Quiero iniciar o retomar mi onboarding de Career Copilot. Hazme una pregunta breve a la vez. Primero confirma si tengo un CV y si quiero usarlo. Antes de leer un archivo, explícame dónde podría procesarse su texto. Si no tengo CV o prefiero no usar el anterior, ayúdame a preparar un CV base con los hechos que yo decida aportar, sin pedir el archivo anterior. Distingue los hechos confirmados de lo que propongas; si algo falta, pregúntamelo o déjalo pendiente. Pídeme revisar el CV base antes de evaluar vacantes. Conserva `draft_only` y no actives integraciones.

El mensaje es una instrucción conversacional para guiarte; no instala el skill ni cambia las reglas del programa. Para iniciar, consultar el estado o retomar un punto de control, usa la [guía de Hermes](HERMES.md) o los pasos comprobados de tu host. Si no quieres usar chat, sigue los [pasos de CV por terminal](../../skills/career-copilot/references/cv-first-onboarding.md#pasos-en-español). Usa `python3.11` o sustitúyelo por tu intérprete verificado de Python 3.11 o posterior en los comandos de abajo.

> Ejecuta el checklist de preparación de Career Copilot en mi espacio privado, sin cambiar nada. Dime qué está listo, qué falta, qué no verificaste o qué no aplica, y dame un solo siguiente paso. No actives ni consultes integraciones.

Con una copia ejecutable local del skill, puedes usar el [checklist de solo lectura](../../skills/career-copilot/references/onboarding.md#read-only-readiness-checklist). Desde la carpeta del skill: `python3.11 -B scripts/onboarding.py --workspace "$WORKSPACE" readiness --lang es`. No requiere Obsidian ni cuentas conectadas. Registrar el CV y revisarlo son pasos distintos: confirma la revisión sólo si comprobaste el archivo actual.

Si el chat se interrumpe o dice que guardó algo que no has comprobado, retoma la misma carpeta privada y verifica el estado guardado antes de repetir la solicitud. Si usas Hermes, consulta [cómo retomar y comprobar qué sigue](HERMES.md#retoma-y-comprueba-qué-sigue). El checklist usa los datos guardados, no el resumen del chat.

Si el asistente dice «voy a leerlo» pero no muestra un resultado, no des el CV por revisado ni la propuesta por guardada. Tras autorizar la lectura, indica la ruta local exacta y pídele que ejecute el paso ahora y diga qué leyó o guardó realmente. Si vuelve a quedarse en la promesa, usa los [pasos de CV por terminal](../../skills/career-copilot/references/cv-first-onboarding.md#pasos-en-español) en la misma carpeta privada; comprueba el estado guardado antes de volver a empezar.

### Empieza con un hecho confirmado del CV

Para un primer CV en Markdown o texto UTF-8, crea primero la carpeta privada y elige esta ruta **antes** de ejecutar `start`. En una terminal local, [previsualiza el CV y elige una línea literal](FIRST-CV.md). La vista previa no crea un punto de control. Una vez revisada la línea, guárdala por separado; `pending_confirmation` indica que el hecho aún no se aplicó. Si interrumpes el proceso, usa `status` en la misma carpeta en lugar de reiniciar o guardar de nuevo. Confirma sólo el hecho exacto con el ID de revisión actual, comprueba `confirmed` y sigue con la siguiente pregunta. El CV no cambia y confirmar un hecho no equivale a revisar todo el CV. Si el archivo cambió antes de guardar, vuelve a previsualizar; no reemplaces un punto de control existente. Para PDF, DOCX o un onboarding ya iniciado, usa la ruta completa de arriba. La terminal es la ruta verificada; no se ha verificado el chat autónomo hasta guardar la primera STAR.

### Qué puede hacer Career Copilot con tu CV

- **Ayudarte a redactarlo y mejorarlo.** Puedes pedirle que convierta tus respuestas en un primer borrador, aclare el resumen, quite repeticiones o proponga otra manera de explicar un logro. Tú confirmas las fechas, los cargos, las cifras y los resultados. Si un dato falta, te pregunta o lo deja pendiente. Si usas el [banco de historias](../../skills/career-copilot/references/story-bank-and-career-direction.md), para el CV se seleccionan sólo historias confirmadas y marcadas como compartibles.
- **Usar un CV existente como contexto.** Si autorizas la lectura, el [onboarding](../../skills/career-copilot/references/cv-first-onboarding.md) propone datos para tu perfil y te deja distinguir qué aparece en el CV de lo que el asistente está infiriendo. Tú apruebas o corriges esas propuestas. Tu CV original no se modifica.
- **Revisarlo para una vacante concreta.** Cuando tengas una oportunidad, puedes pedir una [revisión local y opcional](#78-preparar-materiales-específicos-de-la-oportunidad). Esa revisión usa los requisitos de la vacante y tu evidencia para recomendar qué conviene destacar y qué no puedes afirmar todavía. El resultado es un reporte privado, no un archivo de CV corregido.

**Lo que no hace el onboarding:** no crea un CV rellenado, no exporta documentos ni aplica cambios por ti. Tú editas y apruebas tu copia. Career Copilot no envía tu CV ni se postula por ti.

### Cómo darle un formato fácil de leer antes de buscar

Si partes de cero, copia la [plantilla editable en Markdown](../../skills/career-copilot/templates/base-cv.es.md) o la [versión en inglés](../../skills/career-copilot/templates/base-cv.en.md) a una carpeta privada fuera de Git. Usa un nombre nuevo para no reemplazar tu CV anterior. No necesitas una cuenta ni subir nada. La plantilla adapta el [formato con viñetas de Harvard College](https://careerservices.fas.harvard.edu/resources/bullet-point-resume-template/) con este orden: **contacto → nombre → experiencia → liderazgo y actividades → educación → habilidades e intereses**. Si tu formación es tu calificación más relevante, puedes moverla más arriba. Completa sólo hechos que puedas respaldar, elimina campos y secciones que no uses y revisa que no queden marcadores antes de compartir.

Un **ATS** es un sistema que usan algunas empresas para gestionar candidaturas. Si la vacante pide un tipo de archivo, sigue esa indicación. Antes de enviar tu CV, abre la versión final y copia su texto a un editor sencillo: comprueba que nombre, cargos, fechas y secciones aparezcan completos y en el orden esperado. Si el texto sale incompleto o desordenado, simplifica el diseño o exporta de nuevo y repite la comprobación. **Esto ayuda a detectar problemas de lectura; no predice cómo interpretará el archivo un ATS específico.**

**Opcional: exporta tu CV base revisado en Markdown a un DOCX nuevo y editable.** Es un paso aparte del onboarding. Desde la carpeta del skill, con `WORKSPACE` apuntando a tu carpeta privada existente fuera de Git:

```sh
python3.11 -B scripts/cv_export.py --workspace "$WORKSPACE" --cv cv-base.md --output cv-editable.docx --lang es
```

Esto sólo muestra una vista previa. Usa tus propios nombres de archivo, revisa el origen y el destino, y ejecuta el mismo comando con `--write` si quieres crear esa copia exacta. Cuando te lo pida la terminal, escribe `EXPORTAR`. No sobrescribe el original ni otro archivo, no envía el DOCX y no toca el tracker. No convierte PDF ni verifica los hechos de tu CV. Consulta la [referencia de exportación local](../../skills/career-copilot/references/base-cv-docx-export.md#español) para revisar los formatos admitidos y comprobar el resultado.

Usa la [revisión local de formato sin vacante](../../skills/career-copilot/references/requirement-matrix-and-cv-review.md#standalone-local-format-check) con un CV que autorices dentro de tu espacio privado. Desde la carpeta del skill: `python3.11 -B scripts/cv_format.py --workspace "$WORKSPACE" --cv cv-final.docx --lang es`. Usa el nombre de tu propio archivo. El reporte distingue lo que pudo extraer, posibles problemas de formato y lo que no pudo verificar. No sube el archivo, no pide vacante ni matriz y no da puntaje ni garantía ATS. Para comparar tu evidencia con una vacante concreta, usa la revisión con matriz por separado.

### Elige según el estado de tu CV

- **Tengo un CV que quiero usar.** Si tu host dispone de lectura local aprobada, puedes partir de un archivo `.pdf`, `.docx`, `.txt` o `.md`. Career Copilot propone información, señala qué salió del documento y qué es una inferencia. Tú confirmas, corriges o descartas antes de guardar las propuestas. El original no se copia al repositorio ni al perfil instalado.
- **Mi CV está desactualizado.** Úsalo sólo para la experiencia histórica que todavía puedas confirmar. Anota qué cambió: responsabilidades, proyectos, resultados, formación, fechas y objetivo actual. Pide un borrador que mantenga lo vigente y señale huecos por revisar. Si no puedes sostener una métrica, redáctala sin cifra o déjala fuera. No sobrescribas tu original para corregirlo.
- **No tengo CV, o tengo uno que prefiero no proporcionar.** Crea un documento nuevo. Comienza con la información que sí quieres usar: tipo de puesto que buscas, experiencias relevantes con rol y fechas o periodos confirmados, qué hiciste, qué resultado puedes explicar, y formación o certificaciones pertinentes. Si apenas empiezas, pueden servir proyectos, prácticas o voluntariado; descríbelos por lo que fueron. Puedes escribirlo tú primero o pedir preguntas y un borrador de texto con tus respuestas. **No necesitas un PDF:** basta un borrador de texto que puedas guardar y revisar. Si no quieres proporcionar tampoco el contexto del nuevo CV, detén la personalización; no sustituyas esos datos con suposiciones.
- **Mi archivo no se puede leer.** Si existe OCR local apropiado y lo autorizas, puedes usarlo. Si no, transcribe las secciones relevantes o vuelve a construir la versión de texto. No subas el original a un servicio externo de extracción sólo para desbloquear el paso.

### Qué más te preguntará y cómo sabes que terminaste

- Confirma **roles objetivo, nivel, fortalezas, evidencia profesional y al menos un país o ubicación donde puedas buscar**. Define cómo quieres que se actualice tu registro de vacantes: por ejemplo, que te pregunten antes de cambiarlo. Una dirección en el CV no confirma tu elegibilidad ni tu disposición a mudarte.
- Puedes omitir compensación, empresas objetivo e integraciones si no quieres definirlas ahora. Mantén `draft_only`. Si cierras la sesión, retoma desde el punto de control del mismo espacio privado.
- Antes de avanzar a la búsqueda activa, revisa que el CV base sea utilizable, que el onboarding no tenga preguntas obligatorias pendientes y que el perfil y las reglas se hayan guardado. Finalizar el onboarding no modifica el tracker.

> **Qué exige el software.** El [onboarding](../../skills/career-copilot/references/onboarding.md) te permite terminar con respuestas manuales si no tienes CV; no te exige crear uno. Si declaras que sí tienes un CV, registra su ruta local antes de usar `cv-skip` para continuar manualmente cuando no se pueda extraer el texto. **Revisar un CV base antes de pedir recomendaciones personalizadas es una regla de esta guía, no un bloqueo automático del software.** Si no quieres usar el archivo anterior, prepara un CV base nuevo con los datos que sí decidas compartir. El borrador en el chat no es una exportación.

### Opcional: elige dónde buscar vacantes

Durante el onboarding, una vez que confirmes los puestos y los países o ciudades donde quieres buscar, pídele a Career Copilot que te sugiera fuentes. También puede tomar en cuenta las industrias, modalidades y empresas objetivo que decidas compartir. Sigue los [pasos completos de Radar](#radar-paso-a-paso).

1. **Revisa la búsqueda antes de ejecutarla.** Si tu asistente tiene búsqueda web pública, Career Copilot puede buscar bolsas de trabajo y páginas de carreras de empresas con tu permiso. No envía tu CV, nombre ni datos de contacto en las consultas. Si no hay búsqueda pública o no la autorizas, usa el catálogo local y los enlaces que tú aportes, o salta este paso.
2. **Elige qué fuentes conservar.** Las bolsas de trabajo y páginas de carreras son enlaces **para que tú explores**. El Radar puede consultar automáticamente **tableros públicos verificados de Greenhouse o Lever** cuando le pidas una búsqueda. Que se sugiera una fuente no significa que haya una vacante adecuada para ti ni que seas elegible para postularte.
3. **Revisa la vista previa, confirma y comprueba lo guardado.** Career Copilot guarda sólo las fuentes que apruebes en `radar-sources.json`, dentro de tu espacio privado. Pídele que vuelva a leer la lista guardada de fuentes manuales y automáticas. Una propuesta en el chat no es una configuración guardada. Guardar fuentes no activa una agenda, no cambia una existente, no actualiza tu tracker ni te postula a vacantes.

> Con los puestos y ubicaciones que confirmé, sugiéreme dónde buscar vacantes. Muéstrame las consultas públicas antes de ejecutarlas y pídeme permiso. Separa los enlaces que yo puedo explorar de los tableros que puede consultar el Radar. Muéstrame qué se guardaría y espera mi aprobación. Después de guardar, vuelve a leer la lista. No programes búsquedas ni cambies mi tracker.

---

## 6. Configurar el modo de trabajo seguro

Antes de empezar a evaluar vacantes, toma **dos decisiones separadas**: qué puede cambiar Career Copilot en tu registro privado y qué puede hacer fuera de ese espacio.

1. **Abre la sesión del host donde instalaste Career Copilot** y confirma la misma carpeta privada que usaste en el onboarding. No necesitas editar archivos de configuración a mano para el inicio recomendado: contesta la fase de permisos del onboarding.
2. **Registro privado de vacantes:** para empezar, elige `ask` («pregúntame antes de guardar»). El onboarding también acepta `deny` («no autorices actualizaciones») y `allow` («permite actualizaciones locales según tu política»). Esta elección no da permiso para actualizar Google Sheets ni para postularte.
3. **Acciones externas:** conserva `draft_only`. Puedes trabajar con borradores y lecturas que autorices; aprobar el texto de un borrador no permite enviarlo. `confirm_each_external` es una opción avanzada para operaciones que el producto sí admite: no habilita funciones que no existen y no sustituye la confirmación específica. Si quieres bloquear el modo de forma persistente, consulta `start --lock-draft-only` en la [guía de Hermes](HERMES.md) antes de usarlo: no es un interruptor que puedas revertir desde el onboarding.

**Copia en el chat de Career Copilot:**

> Ayúdame a revisar los permisos de mi espacio privado. Quiero conservar `draft_only`, que me preguntes antes de actualizar mi tracker local (`ask`) y dejar desactivadas las integraciones. Muéstrame primero qué está configurado y qué falta. Si hay que cambiar algo, dime exactamente qué respuesta se guardará en el onboarding y espera mi confirmación. No cambies el tracker ni hagas acciones externas.

**Cómo saber que quedó.** Pide que lea el estado del onboarding y, una vez finalizado, vuelva a leer la política guardada en `profile.yaml` y `rules.yaml`. Debe distinguir **lo propuesto** de **lo que ya está guardado**; si no puede leer los archivos en tu host, que te indique cómo comprobarlo en la guía de ese host. Si sólo viste una confirmación en el chat, todavía no lo des por configurado.

---

## 7. De tus historias a una oportunidad real

El orden recomendado es CV y evidencia → historias STAR → vacantes → entrevista y seguimiento. Así no empiezas desde cero cuando te llaman. Trabaja con tu propia experiencia y tu propia oportunidad; cada paso debe dejar algo que puedas revisar o reutilizar.

**Cómo usar los mensajes de esta sección:** cópialos en tu sesión privada de Career Copilot y sustituye lo que vaya entre `< >` por tus propios datos. Un mensaje no instala herramientas ni concede acceso por sí solo. Si una capacidad no está disponible en tu host, pide que te indique qué falta y que separe lo que pudo hacer de lo que sólo propone. No pegues contraseñas, tokens ni información profesional en una conversación pública.

### Atajo: ya tengo una vacante o entrevista

Con tu CV base revisado, aporta la publicación oficial o la descripción que te enviaron. Pide que separe requisitos confirmados, evidencia de tu experiencia y dudas. Elige una historia STAR que responda al requisito más importante y prepara una pregunta para aclarar lo que falte. Si no se puede verificar que la vacante sigue abierta, márcala como no verificada. No hace falta terminar todas tus historias para aprovechar esta oportunidad, ni contactar a nadie para preparar tu decisión.

> Ya tengo <una vacante o una entrevista>. Usa mi CV base revisado y la descripción que te comparto. Identifica el requisito más importante, una experiencia que pueda explicar y una pregunta para aclarar lo que falte. Si no puedes comprobar que la publicación sigue abierta, dilo. No contactes a nadie ni cambies mi registro.

### Si todavía no tienes un puesto objetivo

> Todavía no sé qué puestos buscar. Muéstrame cómo usar el comando de exploración local con mi CV base revisado. No leas mi CV en este chat ni guardes nada por mí.

Ejecuta tú el [flujo local](../../skills/career-copilot/references/role-exploration.md) en una terminal privada de un Mac con el modelo en dispositivo disponible. La herramienta contrasta dos fragmentos que tú elijas con tu CV revisado y propone hipótesis de rol, no un veredicto de encaje. Elige A, B, ambos o ninguno; guardar la vista previa exacta requiere confirmación separada. Retoma el plan en la misma carpeta privada sin volver a abrir el CV. El plan es local y no cifrado; no conserva la conversación ni cambia el tracker.

**Sin el modelo en dispositivo:** En una nota privada, anota dos opciones: **Posible puesto → hecho que puedes ubicar en tu CV revisado → cómo podría transferirse → qué no sabes → una acción para comprobarlo.** Quédate con una o dos acciones que elijas, sin copiar el CV ni conservar toda la comparación. Por ejemplo, compara dos descripciones de ese puesto y anota si exigen administrar presupuesto propio o sólo coordinar. Si sólo puedes respaldar una ruta, deja la segunda en blanco. Esta alternativa manual no crea un plan guardado de Career Copilot ni requiere una cuenta.

### 7.1 Definir dirección y criterios de decisión

- Revisar objetivos, tipos de rol, industria, ubicación, modalidad, nivel, criterios deseables y no negociables.
- Diferenciar preferencias de reglas de descarte para no presentar una sugerencia como una decisión ya tomada.
- Establecer qué evidencia necesitará una vacante para considerarse actual, elegible y suficientemente entendida.

**En el chat:**

> Revisa los objetivos que ya confirmé en mi perfil. Pregúntame qué roles, nivel, ubicaciones y modalidad busco. Separa requisitos indispensables, preferencias y datos que aún no he decidido. Muéstrame los criterios antes de guardarlos; no conviertas una preferencia en descarte automático.

**Por qué va primero.** Evita invertir tiempo en oportunidades incompatibles y da un marco consistente para evaluar fit.

### 7.2 Consolidar la evidencia profesional

- Revisar CV, perfil, logros, responsabilidades, resultados y competencias con fuentes o recuerdos que puedan confirmarse.
- Distinguir lo que está comprobado de lo que debe verificarse o reformularse.
- Identificar los huecos que requieren recuperar contexto antes de usar una afirmación en un CV, mensaje o entrevista.

**En el chat:**

> Usa sólo mi CV base y los antecedentes que aprobé en mi espacio privado. Ayúdame a elegir logros que pueda respaldar para <tipo de puesto>. Para cada uno, separa qué hice yo, qué resultado puedo sostener y qué dato falta. No inventes métricas ni edites mi CV.

**Por qué va antes de buscar intensamente.** Una base débil produce evaluaciones y materiales inconsistentes, incluso si la vacante es buena.

### 7.3 Preparar las historias STAR antes de buscar vacantes activamente

- Identificar experiencias con suficiente evidencia para responder preguntas frecuentes de liderazgo, conflicto, ejecución, resultados, aprendizaje y colaboración.
- Convertir cada experiencia en una historia breve con situación, tarea, acciones verificables y resultado, sin inventar métricas ni atribuirse trabajo ajeno.
- Marca qué historias están listas, cuáles requieren información adicional y qué competencias demuestra cada una. Separa lo que puedes contar en entrevista de nombres, cifras internas u otros detalles que deban seguir siendo confidenciales.
- Empieza con una historia tuya: ¿qué estaba pasando?, ¿qué te tocaba resolver?, ¿qué hiciste tú?, ¿qué cambió y cómo lo sabes? Guárdala como borrador hasta confirmar la respuesta. La meta es una historia que puedas explicar con tus palabras, no una colección perfecta.

**En el chat:**

> Ayúdame a convertir <una experiencia real que te voy a contar> en mi primera historia STAR. Pregunta una cosa a la vez: situación, responsabilidad, acciones y resultado. Señala qué evidencia me falta y qué detalles deben quedarse privados. Muéstrame el borrador. No lo marques como confirmado ni lo guardes en el banco hasta que lo revise y te lo pida.

**Qué obtienes:** un borrador que puedes corregir y practicar. La herramienta de captura devuelve una propuesta; confirmar el texto y guardar un registro en el banco son pasos separados.

Para comprobar que guardaste tu primera STAR, revisa el conteo de historias **reutilizables** del checklist. El banco también puede contener hechos importados de un perfil revisado; un hecho sin situación, tarea y acción no es una historia reutilizable. Se recomienda tener una STAR antes de buscar activamente, pero no es requisito para recibir recomendaciones personalizadas basadas en tu CV revisado.

**Por qué va antes de buscar intensamente.** Una entrevista puede concretarse con poca anticipación. Tener historias verificadas desde el inicio evita construir respuestas bajo presión, ayuda a detectar vacantes donde la experiencia realmente encaja y acelera la preparación posterior.

### 7.4 Preparar los activos profesionales base

- Revisar CV, resumen profesional, evidencias seleccionadas y otros activos que la persona use, conservando la versión aprobada como referencia.
- Preparar variantes o borradores adaptables sólo cuando haya evidencia suficiente para sostenerlos.
- Mantener una separación clara entre material base reusable y materiales específicos de una vacante.

**En el chat:**

> Con mi CV base y mis historias confirmadas, propón un resumen profesional breve y señala qué logros vale la pena conservar en mi versión general. Indica qué información respalda cada cambio. Mantén el original intacto; muéstrame el texto para que yo decida qué pasar a una copia.

**Por qué va aquí.** Con evidencia y STAR listas, los activos pueden ser coherentes entre sí y requerir menos reescritura para cada oportunidad.

**Opcional: revisa una sección de tu perfil de LinkedIn en tu propia terminal.** Ejecuta la [revisión guiada](../../skills/career-copilot/references/linkedin-profile-review.md) desde la carpeta del skill:

```sh
python3.11 -B scripts/linkedin_profile_review.py --section headline --lang es
```

Usa `--section about` para «Acerca de» o `--section experience` para las viñetas de un solo puesto histórico. Ingresa sólo el texto que quieras revisar y elige redacción que hayas confirmado y que puedas compartir. Compárala con la sección actual y decide por separado si la conservas, aceptas el borrador o lo descartas. Aceptar muestra un bloque para copiar; no lo guarda ni lo publica. No inicia sesión, no extrae datos, no usa un modelo y no abre tu CV ni tu banco de historias. Evita datos confidenciales en la terminal.

**Vista previa alternativa:** el [prototipo de titular](../../skills/career-copilot/references/linkedin-headline-review-prototype.md) compara una propuesta con el texto que ya autorizaste para uso público. Si falta evidencia, conserva el titular; nada se publica.

### 7.5 Descubrir, validar y evaluar vacantes

- Empieza con una publicación oficial que hayas encontrado o una descripción que alguien te comparta. Si [guardaste fuentes durante el onboarding](#opcional-elige-dónde-buscar-vacantes), abre los enlaces manuales o pídele al [Radar que consulte los tableros automáticos que elegiste](#radar-paso-a-paso). El Radar no busca en cualquier bolsa de trabajo. Consulta la [referencia avanzada](QUICKSTART.md) para importaciones privadas.
- Revisar requisitos, elegibilidad, fecha, modalidad, contexto de la empresa y señales de ajuste contra los criterios definidos.
- Evaluar fit con evidencia del perfil, señalando coincidencias, huecos, riesgos e información desconocida.
- Descartar, aplazar o priorizar con justificación revisable; no transformar una recomendación en una aplicación automática.

**En el chat:**

> Evalúa esta vacante <enlace oficial o descripción> contra mi perfil y criterios confirmados. Separa requisitos, coincidencias con evidencia, experiencia transferible, brechas y preguntas. Indica qué pudiste verificar en la fuente y qué sigue sin confirmar. Recomiéndame si vale la pena avanzar y por qué. No postules ni actualices el tracker.

**Opcional: aprende de una muestra pequeña que ya revisaste.** Si tu copia incluye [Una brecha, una práctica, una evidencia](../../skills/career-copilot/references/practice-evidence.md), usa el comando experimental en tu terminal con tu propio archivo JSON privado. Muestra cuántas veces aparece cada requisito que agrupaste en esa muestra, no qué demanda el mercado. Elige una sola práctica y sólo para una brecha que tú confirmes. El comando muestra el plan sin guardarlo ni actualizar el tracker.

**Por qué va después de la preparación base.** La evaluación puede aprovechar criterios, historias y activos ya validados para priorizar con mayor rapidez y precisión.

### 7.6 Registrar prioridades y próximos pasos

- Incorporar al tracker privado sólo las oportunidades que la persona decida conservar.
- Registrar estado confirmado, origen, evidencia mínima, fecha relevante, riesgos, siguiente paso propuesto y qué información falta.
- Evitar alterar estados sólo por inferencia o por falta de respuesta; separar hechos de suposiciones.

**En el chat:**

> Para esta vacante <enlace o ID>, revisa si ya existe en mi tracker privado. Muéstrame la fila existente o propón una nueva con el estado confirmado y el siguiente paso. No escribas todavía. Si luego apruebo una actualización local, vuelve a leer la fila y confirma qué cambió.

Una recomendación de encaje no cambia el estado del proceso. Por ejemplo, preparar una aplicación no equivale a haberla enviado.

**Por qué va aquí.** Un registro estructurado evita duplicados, conserva el razonamiento de prioridad y hace visibles los seguimientos reales.

### 7.7 Investigar empresa, rol y personas relevantes

**Para profundizar:** [Human Path e investigación de entrevistadores](../../skills/career-copilot/references/human-path-and-interviewer-research.md) separa hechos con fuente y fecha de hipótesis. Puedes [revisar una exportación privada de conexiones de LinkedIn](../../skills/career-copilot/references/linkedin-human-path-import.md) para una vacante específica; una coincidencia es una pista, no identidad verificada ni permiso para contactar.

- Construir un brief de empresa y rol a partir de fuentes actuales y verificables.
- Si corresponde, usar Human Path o investigación de entrevistadores para distinguir hechos, hipótesis, relación con el proceso y vigencia.
- Preparar preguntas para entrevista o reunión informativa sin asumir que encontrar a alguien autoriza contactarlo.

**En el chat:**

> Para <empresa y rol>, prepárame un resumen breve usando las fuentes que puedas consultar. Para cada dato importante, indica su fuente y separa lo comprobado de las hipótesis. Si te doy nombres de posibles entrevistadores, no los des por confirmados sin evidencia. No contactes a nadie.

**Por qué va después de priorizar.** La investigación profunda se reserva para oportunidades con suficiente ajuste e interés, evitando gastar tiempo en descartes.

### 7.8 Preparar materiales específicos de la oportunidad

- Si quieres revisar tu CV para esta oportunidad, pide el [reporte local de revisión de CV](../../skills/career-copilot/references/requirement-matrix-and-cv-review.md). Requiere un CV local que autorices y una matriz privada de los requisitos de la vacante. Lee `.txt`, `.md` y `.docx`; para `.pdf` necesita `pdftotext` instalado localmente.
- Lee por separado las **recomendaciones de contenido** —evidencia directa, experiencia transferible, brechas y requisitos sin evidencia— y las **señales de lectura** —si se pudo extraer el texto, posibles tablas o columnas y líneas repetidas que conviene revisar—. El reporte no modifica el original, no propone texto de reemplazo por sí solo, no prueba el ATS de la empresa y no da una puntuación ni garantiza pasar filtros.
- Si una recomendación te sirve, puedes pedir un borrador de redacción en la conversación y decidir si lo incorporas a una copia. Aplica el mismo criterio a mensajes, preguntas y argumentos de encaje con la vacante.
- Verificar que cada afirmación importante tenga sustento y que los huecos no se oculten con lenguaje ambiguo.
- Dejar explícito qué partes requieren revisión humana antes de ser usadas fuera del workspace.

**En el chat:**

> Quiero una revisión local de mi CV para <enlace o ID de la vacante>. Antes de leerlo, confirma qué archivo usarás y qué matriz de requisitos corresponde a esta vacante; si no existe, dime qué necesitas para prepararla. Separa legibilidad, experiencia respaldada y brechas. Devuélveme recomendaciones y deja el archivo original intacto. No envíes nada.

**Por qué va aquí.** Los materiales se vuelven específicos sólo después de comprender la vacante, la empresa y el perfil; así se evita personalizar para una oportunidad mal evaluada.

### 7.9 Decidir si habrá contacto, referido o aplicación

- Revisar destinatario, propósito, momento, contenido, fuente de la relación y consecuencias antes de cualquier acción externa.
- Solicitar una autorización explícita para la acción concreta; una investigación, un borrador o una integración no son autorización para actuar.
- Si la persona decide proceder, ella ejecuta o usa exclusivamente una ruta autorizada y verificable.

**En el chat:**

> Ayúdame a decidir si me conviene postularme, pedir una introducción o esperar. Si recomiendas contacto, prepara un borrador y dime qué debo confirmar sobre el destinatario, canal y propósito. No envíes, no postules y no marques nada como enviado o aplicado.

**Flujo local opcional: pedir una presentación a alguien que ya conoces (ruta por terminal).** Parte de una oportunidad en tu tracker e identifica a una persona que tú ya conozcas. Aclara de dónde se conocen y por qué podría presentarte, y verifica su vínculo actual con la empresa. Puedes [previsualizar y registrar la petición en tu carpeta privada](../../skills/career-copilot/references/ally-introductions.md). Revisa el borrador y decide si lo apruebas. Sólo tú lo envías si decides hacerlo. Un «déjame ver» del aliado no es una presentación. Regístrala sólo cuando realmente los ponga en contacto y registra una respuesta sólo si contesta la persona presentada. Retoma la misma carpeta para comprobar lo guardado. Si no tienes un aliado adecuado o no hay respuesta, sigue por la vía directa; no hay insistencia automática ni cambio de etapa en el tracker.

> Para esta oportunidad de mi tracker, ya conozco a <aliado> y puedo explicar el vínculo. Usa sólo la evidencia vigente de Human Path que te dé. Muéstrame un borrador privado para pedir una presentación, no un referido. No envíes nada, no compartas mi CV ni guardes un registro sin pedirme aprobación por separado.

**Por qué va aquí.** La acción externa debe ser la consecuencia de una decisión informada, no el siguiente paso automático de generar un borrador.

### 7.10 Preparar entrevistas y reuniones

**Empieza por la ficha de entrevista:** [registrar la entrevista](../../skills/career-copilot/references/guided-interview-intake.md) separa empresa, etapa, fuente, logística y preguntas abiertas. Si te asignaron un caso, presentación o assessment, prepara un [brief de evaluación](../../skills/career-copilot/references/assessment-prep.md) con instrucciones, entregables y evidencia confirmada. No inventes fechas ni hagas pasar el brief por un envío.

- Conectar el brief de la oportunidad con las historias STAR previamente confirmadas.
- Preparar respuestas, preguntas, evidencia relevante, hipótesis por validar y una estrategia de conversación sin memorizar afirmaciones inventadas.
- Preparar reuniones informativas como investigación y aprendizaje, no como un mecanismo implícito de referido o contacto automático.

**En el chat:**

> Tengo <entrevista o reunión> para <puesto>. Con la descripción, la etapa que te confirme y mis historias aprobadas, elige qué experiencias conviene practicar, hazme una pregunta a la vez y sugiere preguntas para la otra persona. Si algún dato de la reunión o del entrevistador es incierto, márcalo como tal.

**Por qué va después de una oportunidad concreta.** Las historias ya existen; ahora se seleccionan y adaptan al contexto real, lo que reduce el tiempo de preparación cuando se confirma una entrevista.

**Opcional: ensaya una pregunta conductual en tu propia terminal (experimental).** No requiere un agente, modelo, vacante ni espacio de trabajo. Desde la carpeta del skill:

```sh
python3.11 -B scripts/interview_rehearsal.py --lang es
```

Marca fragmentos por número o cópialos de tu respuesta; presiona Enter para dejar un criterio sin marcar. Recibirás una repregunta y, tras el segundo intento, una comparación de las citas. Sirve para revisar tu propia respuesta, no para calificarte ni verificar lo que afirmas. Consulta la [referencia del simulacro local](../../skills/career-copilot/references/interview-rehearsal-prototype.md) para conocer sus límites. Úsalo antes de la entrevista, no durante, y evita datos confidenciales en la terminal.

### 7.11 Registrar resultados, debriefs y aprendizajes

- Después de una interacción, registrar hechos confirmados, impresiones separadas, compromisos explícitos y próximos pasos reales.
- Hacer debriefs en modo read-only: una interpretación o sentimiento no debe modificar por sí mismo el tracker ni un sistema externo.
- Mejorar historias, criterios y materiales con lo aprendido, manteniendo trazabilidad de qué cambió y por qué.

**En el chat:**

> Ayúdame a revisar lo que pasó en <entrevista o reunión>. Separa hechos, impresiones, compromisos expresos y preguntas abiertas. Propón un aprendizaje y, si corresponde, un borrador de seguimiento. No cambies el tracker ni envíes nada.

**Opcional: [guardar un pendiente STAR](../../skills/career-copilot/references/debrief-star.md).** Si te hicieron una pregunta para la que no tenías un ejemplo defendible, elige esa pregunta y aprueba el registro privado. Al retomarlo, puedes enlazar una historia confirmada, preparar y confirmar otra por separado, o cerrarlo sin historia. Guardar el pendiente no agrega nada al banco. Usa la terminal privada; no cambia el tracker ni el CV.

**Por qué cierra el ciclo.** Los aprendizajes vuelven a fortalecer la base profesional y hacen que el siguiente ciclo de búsqueda sea más preciso.

---

### 7.12 Revisa una oferta antes de decidir

Usa la ficha de decisión cuando tengas una oferta y quieras revisar más que el sueldo base. Separa lo que confirmó la empresa, lo que sigue abierto y lo que te importa a ti. Un dato sin verificar no equivale a cero ni a un «no». La ficha te ayuda a revisar; no puntúa ni elige una oferta.

1. Conserva una copia del registro en tu carpeta privada. Anota la fuente y la fecha de la oferta; revisa el alcance del rol, el responsable directo y el equipo, aprendizaje y trayectoria, modalidad, condiciones de contratación, compensación y prestaciones, y riesgos. Por ejemplo: «Dos días en oficina» puede estar confirmado aunque falte saber cuánto viajarías. «Necesito que los viajes sean previsibles» es tu prioridad, no una condición de la oferta.
2. Prueba la ficha desde la carpeta del skill. El comando usa un registro ficticio; para revisar el tuyo, sustituye la ruta del ejemplo por la de tu archivo JSON privado.

   ```sh
   python3.11 -B scripts/pipeline.py --offer-negotiation examples/synthetic/offer-decision.json --offer-decision es
   ```

3. Verifica que la ficha muestre lo confirmado, las incógnitas, tus prioridades y las preguntas que anotaste. Si la fecha de inicio o quién controla el presupuesto cambiarían tu decisión, escribe una pregunta concreta. Cuando confirmes la respuesta, actualiza tú el registro privado y vuelve a generar la ficha. Si el comando rechaza el archivo, revisa la ruta y el formato JSON o usa la opción manual. El comando sólo lee el archivo indicado y muestra la ficha en tu terminal: sin cuenta, modelo, guardado de ficha, cambio al tracker ni acción externa. Evita mostrar la salida en terminales o chats compartidos.

**Sin el comando:** En una nota privada, escribe una línea por tema: «Confirmado o pendiente / mi prioridad / qué cambiaría mi decisión / qué quiero preguntar». Usa la nota para decidir qué aclarar o conversar. Career Copilot no envía la pregunta ni acepta, rechaza o firma la oferta por ti.

## Radar paso a paso

Usa Radar cuando ya sepas qué puestos o ubicaciones te interesan. Puede leer tableros públicos seleccionados; no es una búsqueda general en internet ni un servicio de postulación automática.

1. **Elige fuentes.** Confirma puestos y ubicaciones en el onboarding y revisa las sugerencias: sugerir un tablero no significa que esté verificado. Conserva enlaces de portales o sitios de empresas para consultar manualmente. Para lectura automática, confirma el identificador del tablero público de Greenhouse o del sitio de Lever y su URL exacta. Guardar fuentes guarda la lista, no crea un horario.
2. **Previsualiza el alcance.** Desde la carpeta del skill instalado, prueba este ejemplo ficticio, sin cuenta ni lectura en vivo:

   ```sh
   python3.11 -B scripts/radar_search.py < examples/synthetic/radar-search-config.json
   ```

   Busca `status: planned`, dos destinos ficticios y cero intentos de GET. No hagas una búsqueda real con esos datos ficticios. Para tus fuentes, verifica primero los destinos exactos. Si guardaste fuentes, usa `python3.11 -B scripts/radar_search.py --workspace "$WORKSPACE"` para ver sus destinos. Añade `--fetch` sólo después de aprobarlos; la lectura real se limita a un GET sin credenciales por feed público de Greenhouse o Lever con identificador confirmado. No abre portales arbitrarios ni páginas que requieren sesión, ni envía tu CV. Revisa la publicación original y la fecha: un resultado vacío o fallido no significa que la vacante cerró.
3. **Pasa un resultado al tracker.** Verifica la publicación manualmente si hace falta. Elige qué resultado guardar y previsualiza el registro o la promoción de su observación en el **mismo** `tracker.csv` privado. Revisa fila, evidencia y cambios. En terminal, `radar_tracker.py record` previsualiza una observación; `record-batch`, un lote. Si tienes un resultado nuevo, usa el [ejemplo de guardado y lectura](RADAR.md#4-previsualizar-aplicar-y-leer-de-vuelta-en-el-único-tracker) con los mismos datos en ambas operaciones. Aplica sólo el plan actual aprobado con `--apply-sha256` y reabre la fila por su ID estable. Un resultado de Radar no es una fila guardada; comprobar que la vacante existe no es postularte. Usa las vistas de potenciales, verificadas o en proceso de ese mismo CSV, no un segundo tracker.
4. **Repite a demanda o programa por separado.** Un horario necesita zona horaria, horas, fuentes, permiso de lectura real y un lanzador habilitado por separado. Consulta el estado y el reporte para saber qué se ejecutó. Pausa el horario y desactiva el lanzador si ya no lo quieres. No escribe en el tracker automáticamente.

**¿No hay un feed compatible?** Pega la publicación o [revisa una exportación privada de vacantes](../../skills/career-copilot/references/acquisition-and-actions.es.md) como insumo aparte. La [selección de proveedor](../../skills/career-copilot/references/provider-selection.md) recomienda una ruta; no consulta nada por sí sola. Sigue con la misma evaluación y aprobación del tracker. Consulta la [referencia de Radar para terminal](RADAR.md) para ver las recetas exactas de fuentes, tracker y programación.

## Opera tu búsqueda semana a semana

- **Revisa el tracker.** Desde la carpeta del skill, ejecuta `python3.11 -B scripts/pipeline.py --review-tracker "$WORKSPACE/tracker.csv" --as-of 2026-12-25`, sustituyendo la fecha de ejemplo. En la [revisión de seguimientos](../../skills/career-copilot/references/tracker-schema.md#read-only-follow-up-review), de sólo lectura, busca `follow_up_overdue` y fechas ausentes o inválidas. Una acción vencida no significa que nadie te respondió. Elige una acción y fecha después de revisar la fila exacta; el comando no guarda ni envía nada. Un borrador no es un intento.
- **Mantén tus empresas objetivo.** [Guarda un registro privado](../../skills/career-copilot/references/target-companies.md) con tu preferencia, la fuente y fecha de la evidencia de empresa, y por separado cualquier evidencia de contactos. Revisa vigencia de empresa y contactos; archiva lo que ya no aplique sin borrar el historial. Esto no autoriza contactar.
- **Revisa una semana.** Usa la [revisión semanal](../../skills/career-copilot/references/weekly-campaign.md) con el tracker, el registro de empresas y un registro de actividad separado. Distingue borradores, intentos y resultados confirmados; anota una referencia para los resultados. Revisa qué vence, qué sigue en espera y un ajuste que valga la pena probar. Si no usas el registro, anota las mismas categorías en una nota privada: eso no crea registros en el producto.
- **Cierra con hechos, no supuestos.** En el [cierre factual](../../skills/career-copilot/references/factual-close.md), registra por separado oferta recibida, aceptación, inicio previsto o ingreso efectivo, con el ID exacto y la fecha. Previsualiza, aprueba y reabre el historial; agrega una revisión para corregir. No cambia el tracker ni cierra otras oportunidades. Los [eventos confirmados](../../skills/career-copilot/references/confirmed-events.md) son un historial separado. El [reporte experimental de conversiones](../../skills/career-copilot/references/conversion-report.md) necesita un grupo de entrada y periodo revisados; si falta evidencia puede omitir una tasa en vez de contar un fracaso.

## Qué más puedes hacer en Career Copilot

- **Usa distintas vistas del banco de historias.** Elige [evaluación, entrevista o CV](../../skills/career-copilot/references/story-bank-and-career-direction.md) para revisar historias confirmadas pertinentes a tu tarea. Una vista no convierte un borrador en un hecho ni autoriza compartirlo.
- **Contrasta la compensación con tu política.** Si tú decides definirla, [compara las condiciones confirmadas con tu política](../../skills/career-copilot/references/compensation-policy.md). Distingue periodicidad, moneda y componentes desconocidos; no trates lo desconocido como cero ni como un descarte automático. Omite la política si no te sirve.
- **Retoma contactos selectivamente.** Para alguien que ya conoces, arma una [ficha de relación](../../skills/career-copilot/references/relationships-and-debriefs.md) con motivo, pregunta y posible siguiente paso. Tú decides si contactas y registras sólo lo que sucedió. No es una lista para contactar automáticamente.
- **Audita las sugerencias de portales.** Ejecuta `python3.11 -B scripts/onboarding.py --workspace "$WORKSPACE" catalog-audit --as-of 2026-12-25`, sustituyendo la fecha de ejemplo, para [revisar la antigüedad de la evidencia registrada](../../skills/career-copilot/references/portal-catalog.es.md). No visita URLs ni prueba cobertura actual; verifica la fuente antes de elegirla.
- **Revisa un snapshot de Hunter.** Prepara un [diagnóstico o paquete de decisión](../../skills/career-copilot/references/hunter-process-review.md) con una exportación privada elegida y su mapeo de campos, no con una hoja en vivo. Revisa el resultado sin reemplazar tu tracker operativo.
- **Prueba sin datos privados.** Sigue la [demo ficticia](DEMO.md) o el [piloto de Gmail sin red](../../skills/career-copilot/references/gmail-inbox-pilot.md). Son recorridos simulados, no pruebas de acceso a cuentas reales. Consulta los [ejemplos de uso](WORKFLOWS.md) para ver comandos y resultados esperados.

- **Si necesitas conservar un plan inicial:** confirma prioridades y próximas acciones antes de guardar tu [plan de búsqueda retomable](../../skills/career-copilot/references/role-exploration.md). Vuelve a consultarlo en la misma carpeta; un plan no programa Radar ni hace postulaciones.

## 8. Revisar, aprobar y ejecutar sólo cuando corresponda

**Propósito.** Mantener el control humano en el punto donde un borrador puede convertirse en una acción con consecuencias.

- Revisar factualidad, evidencia, tono, destinatario, fecha, canal y consecuencias antes de reutilizar un output fuera del workspace.
- Confirmar si la acción es realmente necesaria o si basta con conservar un borrador, una nota o un próximo paso propuesto.
- Dar autorización explícita, vigente y específica sólo para una operación externa concreta cuando exista una ruta que la soporte.
- Verificar el resultado después de cualquier mutación permitida y registrar sólo lo apropiado en el workspace privado.
- Recordar que Gmail no envía mensajes mediante Career Copilot; una persona sigue siendo responsable de cualquier envío por el canal que elija.

**Antes de usar un borrador fuera del espacio privado**, pide una última revisión:

> Revisa este borrador para <destinatario y canal>. Señala afirmaciones sin respaldo, datos privados que sobran y cualquier duda sobre el destinatario o el momento. Dame una versión para que yo la revise. No lo envíes ni registres que se envió.

Si tú haces la acción, confírmala después por separado antes de pedir que se registre. Para una operación admitida por un adaptador, primero revisa su plan y confirma específicamente destino, contenido y acción; ni el borrador aprobado ni la conexión inicial sirven como esa autorización.

**Resultado esperado.** Ninguna investigación, integración o borrador se interpreta accidentalmente como permiso de contactar, aplicar, enviar o publicar.

---

Tras una escritura aprobada con un adaptador, reabre la nota o tarjeta exacta, lee las celdas planeadas o consulta el estado del mensaje previsto. Si no puedes leer el destino o no coincide con lo aprobado, reporta la acción como no verificada; no la repitas a ciegas. Esto aplica a escrituras de adaptadores, no sólo al tracker.

## 9. Mantener, actualizar y pedir ayuda

**Si se rechaza un comando:** conserva `draft_only` para lecturas y vistas previas; no cambies las reglas del host para saltarte el bloqueo. Si la ruta es inválida, corrige la ubicación: privada, fuera de Git y de la instalación, sin enlaces simbólicos. Si falta la aprobación o quedó obsoleta, vuelve a generar el plan, revisa el destino exacto y autoriza de nuevo; no reintentes con el plan anterior. Si pudo haberse escrito algo, consulta el ID, la ruta o las celdas exactas antes de repetir. Verifica la integridad del paquete según tu ruta de instalación (por ejemplo, compara el ZIP descargado de Codex con `SHA256SUMS`). Un paquete verificado no prueba que todas las acciones funcionen por chat nativo.

**Propósito.** Conservar la instalación y el conocimiento privado en condiciones seguras conforme cambia la búsqueda o el host.

- Actualizar o retirar Career Copilot mediante las rutas documentadas para el host, revisando cambios y compatibilidad antes de reemplazar una instalación funcional.
- Mantener respaldos privados y un plan de recuperación del workspace, sin copiarlo a repositorios públicos.
- Corregir problemas empezando por diagnósticos del host, ruta del workspace y documentación de troubleshooting, sin compartir secretos o datos personales en logs públicos.
- Revisar periódicamente criterios, historias, tracker, permisos de integraciones y material profesional para que la información siga vigente.
- Consultar la documentación específica del host y la matriz de compatibilidad antes de asumir que una función o integración está disponible.

**En el chat:**

> Ayúdame a revisar mi instalación de Career Copilot en <host>. Dime qué versión puedes confirmar, si el host encuentra el skill y si está usando el espacio privado que elegí. Separa problemas de instalación, ruta y permisos. Dame el siguiente paso según la guía de mi host; no reinstales, actualices ni borres nada.

Para actualizar, vuelve a la guía de tu host y distingue **la instalación** de **tu carpeta privada**. Si quieres respaldar esta última, la [guía de respaldo cifrado](../../skills/career-copilot/references/encrypted-backups.md) explica cómo crear, verificar y restaurar con `age` en una ubicación nueva. Realiza la prueba de recuperación antes de depender del respaldo y nunca pegues claves privadas o contraseñas en el chat.

**Resultado esperado.** La instalación se mantiene útil, reversible y privada a lo largo de la búsqueda.

---

## 10. Configura integraciones sólo cuando las necesites

**Bitácora privada de acciones:** las aplicaciones avanzadas que usan la auditoría de adaptadores registran `audit/external-actions.jsonl` en la carpeta privada. No es un registro de cada lectura ni vista previa. Revísala localmente por operación, fecha e ID; un intento no es un resultado verificado. Puede contener referencias privadas: no la adjuntes a reportes públicos. Si la archivas, detén antes las operaciones de adaptadores, conserva la copia en un respaldo privado y no borres el workspace ni la confundas con los registros de evidencia de cada flujo.

Puedes terminar el recorrido principal sin habilitar ninguna. Elige una únicamente si ya reconoces el problema que te resolvería y está disponible en tu host.

**Para Gmail o Google Sheets:** sigue la [instalación y autenticación de `gws`](https://github.com/googleworkspace/cli#authentication). La guía de la CLI distingue la preparación interactiva con `gcloud` de la configuración manual de OAuth. Abre tú la autorización en el navegador, elige la cuenta correcta y revisa los permisos solicitados: para las primeras pruebas usa sólo el servicio que necesitas y, donde se ofrezca, permisos de lectura. No entregues credenciales, códigos ni tokens al chat, ni hace falta cambiar `draft_only` para comprobar una lectura. Si tu cuenta no permite ese acceso o tu host no puede ejecutar el adaptador local, sigue la alternativa manual.

### 10.1 Conectar Gmail — opcional

**Avanzado:** `gmail-triage` puede guardar una referencia privada de un mensaje elegido. `gmail-reconcile` sólo calcula un plan con esa evidencia y un snapshot validado; no modifica el correo ni la hoja. Ambos son distintos del lector de solo lectura por reglas; consulta [adaptadores](ADAPTERS.md).

**Bandeja opcional por reglas.** En la [guía del lector dedicado](../../skills/career-copilot/references/gmail-inbox.md), prueba `plan` con reglas ficticias antes de autorizar una cuenta. Para una lectura real usa su OAuth separado y de sólo lectura desde una terminal privada, no la autorización del adaptador anterior que se describe abajo. Verifica la cuenta y el rango, lee primero los encabezados y sólo extrae texto elegible si lo pides. Revisa sin red las alertas o una entrevista agendada y confirmada. Puedes aprobar cambios seleccionados en el CSV local sin modificar Gmail.

**Propósito.** Recuperar contexto útil de correos relacionados con tu búsqueda sin convertir tu bandeja en una fuente de acciones automáticas.

#### Cuándo vale la pena conectarlo

Gmail puede ser útil si quieres encontrar conversaciones de recruiters, fechas de entrevistas, procesos abiertos, mensajes pendientes o evidencia puntual para revisar. Puede ahorrarte la búsqueda manual entre decenas de hilos y ayudarte a preparar un brief más completo.

No necesitas conectarlo para usar Career Copilot. Si prefieres revisar el correo tú mismo, puedes aportar sólo el contexto mínimo necesario a tu workspace privado.

#### Requisitos antes de conectarlo

1. Usa una ruta ejecutable que pueda ejecutar los scripts del core localmente. Los comandos de adaptadores publicados actualmente usan la ruta del perfil instalado de Hermes; en otro host ejecutable deben invocarse desde su checkout local conservando el mismo contrato de privacidad/autorización.
2. Ten un workspace privado inicializado y conserva `draft_only` al principio.
3. Instala y autentica localmente una CLI `gws` compatible siguiendo su documentación oficial. Las credenciales, IDs y archivos de autorización permanecen locales; nunca se copian al repositorio, a un prompt, a una issue ni a una guía pública.
4. Decide qué cuenta y qué alcance necesitas antes de ejecutar una búsqueda. Empieza con una consulta pequeña y explícita.

#### Ruta de configuración y primera prueba

1. Revisa la [referencia de adaptadores](ADAPTERS.md) y la documentación oficial de la CLI `gws` que utilizarás.
2. Configura la autenticación en tu máquina y revisa los permisos que te solicita. `gws --help` sólo indica que la CLI está instalada; no confirma que tengas acceso a tu Gmail.
3. Define la ruta local del adaptador de tu instalación. En Hermes, la guía usa el skill instalado dentro de tu perfil; no pegues paths privados en documentación pública.
4. Haz primero una búsqueda de sólo lectura por un asunto que reconozcas o una fecha acotada. Si la búsqueda se ejecuta en la cuenta correcta y devuelve coincidencias para el asunto esperado, ya comprobaste el acceso de búsqueda. Si no hay coincidencias, no concluyas que falló la conexión: ajusta la búsqueda y, si recibes un error de permisos, revisa la autenticación o sigue por la ruta manual.

**Después de autenticarte, copia en el chat:**

> Quiero comprobar una lectura en Gmail con la cuenta que acabo de autorizar. Busca sólo el asunto <asunto que reconozco> en los últimos <días> y dime si encontraste coincidencias, con un máximo de tres resultados. No abras cuerpos de mensajes, no marques nada como leído y no guardes resultados. Distingue entre «sin coincidencias», «sin autorización» y «no se ejecutó».

Si prefieres usar Terminal, la [sección de Gmail](ADAPTERS.md#gmail) documenta `gmail-search`; el comando admite `--max-results 3` para acotar la prueba. Verifica tú que la cuenta sea la esperada antes de autorizar la consulta.

**Operación avanzada, no necesaria para conectar Gmail:** marcar como leído es una escritura. En `draft_only` está bloqueada. La ruta compatible requiere `confirm_each_external`, el hash vigente del plan revisado, confirmación exacta y una lectura posterior.

#### Qué puede hacer y qué no puede hacer hoy

- Puede buscar y leer correo cuando tú lo solicitas; también puede hacer triage de un mensaje explícito y mantener evidencia mínima privada y revisable.
- Puede preparar texto de borrador local a partir de tu instrucción.
- **No puede enviar, responder, reenviar ni crear borradores en Gmail.** Conectar Gmail no crea autorización de contacto.
- Un correo no cambia automáticamente tu tracker: cualquier hecho requiere revisión explícita, evidencia suficiente y una decisión humana.

#### Si decides no conectarlo

- El flujo principal permanece disponible con tu CV, perfil, historias, tracker y materiales privados.
- Puedes buscar tu correo manualmente, resumir lo relevante con tus palabras y usar ese contexto para pedir una propuesta.
- El único costo es operativo: recuperar fechas, hilos y contexto llevará más trabajo manual.

**Para dejar de usarlo.** Deja de invocar el adaptador y, si ya no necesitas el acceso de esa credencial, revisa cómo revocarlo en Google antes de hacerlo: podría afectar otros usos de la misma autenticación. Elige qué evidencia privada ya guardada quieres conservar.

**Resultado esperado.** Gmail, si lo eliges, se convierte en una fuente de evidencia bajo tu control; no en un mecanismo de envío ni automatización de tu proceso.

---

### 10.2 Conectar Obsidian — opcional

Usa una carpeta real para el vault y un destino Markdown relativo dentro de ella. Mantén ambos fuera de Git y evita enlaces simbólicos en las rutas. La vista previa no indica si el destino será reemplazado: abre ese destino por separado y respalda una nota existente antes de aprobar su reemplazo. El adaptador opcional de Kanban proyecta una tarjeta revisada en una columna explícita; revisa la tarjeta exacta y reabre el board tras aprobar la escritura por separado.

**Propósito.** Mantener investigación, decisiones, briefs y aprendizajes en notas privadas y navegables cuando Obsidian ya forma parte de tu forma de trabajar.

#### Cuándo vale la pena conectarlo

Obsidian puede ayudarte si quieres que una investigación de empresa, un brief de entrevista o un debrief no desaparezcan al cerrar una conversación. Bien usado, convierte aprendizajes dispersos en un historial privado que puedes revisar cuando llegue la siguiente oportunidad.

#### Requisitos antes de conectarlo

1. Tener un vault que tú controles y puedas respaldar.
2. Mantenerlo fuera de la distribución, del checkout y de cualquier repositorio Git; no debe ser un symlink.
3. Tener un workspace privado y una política de acciones compatible. Las escrituras son mutaciones: en `draft_only` se puede revisar un plan, pero el apply queda bloqueado.
4. Elegir una estructura sencilla de carpetas y notas antes de escribir: por ejemplo, un área para briefs, otra para entrevistas y otra para aprendizajes.

#### Ruta de configuración y primera nota

1. Revisa la sección [Obsidian de la referencia de adaptadores](ADAPTERS.md#obsidian).
2. Define la ruta del vault privado de forma local, no en el repositorio ni dentro del paquete.
3. Pide primero una **previsualización** de una nota: contenido, ruta relativa y propósito. Revisa que no contenga datos que no quieres conservar como memoria durable.
4. La vista previa debe mostrar la ruta relativa y devolver el identificador de aprobación del plan; no cambia el vault. No muestra el texto ni detecta si se reemplazará una nota. Revisa el archivo fuente y el destino por separado. Si decides escribir, usa un destino nuevo salvo que quieras reemplazar la nota y tengas respaldo. Con la política compatible, el adaptador vuelve a leer el contenido escrito; en `draft_only` conserva la vista previa o agrega tú la nota por separado.
5. Mantén la regla de oro: el vault es una capa de notas privadas; no sustituye tu tracker ni convierte una hipótesis en un hecho.

**En el chat, con tu carpeta de Obsidian y la nota fuente ya elegidas:**

> Quiero previsualizar una nota de Obsidian, sin escribir. Usa la ruta del vault privado que te confirme, la nota Markdown local que yo elija y la ruta relativa <por ejemplo, CareerCopilot/Entrevistas/Mi nota.md>. Muéstrame la ruta relativa y si el adaptador devolvió `dry_run`. Voy a revisar el texto fuente y el destino por separado. No uses `--apply`.

No se inicia sesión en Obsidian para este flujo: el adaptador usa rutas y un archivo Markdown local. Si el host no puede ejecutar `obsidian-write`, revisa el texto y crea la nota manualmente en el vault que elegiste. Una vista previa válida no equivale a haber escrito la nota.

#### Qué puede hacer y qué no puede hacer hoy

- Puede preparar un plan de escritura Markdown acotado al vault configurado y, con aprobación/condiciones correctas, escribir una nota específica.
- Rechaza rutas absolutas o intentos de salir del vault; también rechaza vaults que sean symlinks, estén en la distribución o vivan en Git.
- Puede proyectar un artefacto revisado en un tablero Kanban local bajo reglas estrictas; no escanea el vault, no importa contenido de un tablero y no sincroniza una base de datos remota.
- No debe tratar el board como fuente autoritativa del tracker ni sincronizar información sin revisión.

#### Si decides no conectarlo

- Career Copilot sigue funcionando con su workspace privado y archivos propios.
- Puedes conservar notas manualmente en otra herramienta o limitarte a los artefactos privados del proceso.
- El costo es de organización: tendrás menos enlaces y continuidad entre briefs, decisiones y aprendizajes de oportunidades distintas.

**Para dejar de usarlo.** Deja de pasar la ruta del vault al adaptador. Eso no borra tus notas; decide su conservación en Obsidian.

**Resultado esperado.** Obsidian se vuelve una memoria privada opcional y controlada; no un repositorio público ni un permiso para escribir sin revisar.

---

### 10.3 Conectar Google Sheets — opcional

Para un rango exacto, `sheets-update` puede previsualizar una actualización directa. Para localizar un registro y previsualizar la conciliación, usa `sheets-reconcile` antes de considerar `sheets-reconcile-apply`. Tras una escritura aprobada, confirma la hoja, la fila y las celdas exactas con una lectura posterior; estas rutas también cotejan los valores devueltos. Si algo no coincide o se interrumpe un lote, inspecciona las celdas reales antes de volver a planear. Un fallo de verificación no significa que la escritura se haya revertido.

**Propósito.** Usar una hoja de cálculo u otro registro compatible cuando necesitas una vista tabular de oportunidades, etapas y próximos pasos.

#### Cuándo vale la pena conectarlo

Esta opción puede servir si ya trabajas con una hoja como fuente de verdad, necesitas revisar muchos procesos en una vista familiar o quieres comparar de forma disciplinada un registro externo con el tracker privado.

#### Requisitos antes de conectarlo

1. Decide qué sistema será la fuente de verdad: el tracker local, una hoja concreta o un proceso de reconciliación entre ambos.
2. Define quién puede modificar esa fuente de verdad y qué campos no deben tocarse automáticamente.
3. Configura `gws` localmente siguiendo la documentación oficial y conserva credenciales/IDs sólo en tu entorno privado.
4. Empieza siempre por lectura, dry-run o un plan de reconciliación; no por una escritura masiva.

#### Ruta de configuración y primera prueba

1. Revisa [Google Sheets en la referencia de adaptadores](ADAPTERS.md#google-sheets).
2. Declara explícitamente hoja, rango, encabezados y campos que se pueden comparar. Una ruta segura no adivina dónde están los datos.
3. Empieza por `sheets-read` para comprobar que estás leyendo el rango correcto. `sheets-reconcile` puede proponer crear, actualizar, no cambiar o parar para revisión: es de sólo lectura y no acepta `--apply`. `sheets-reconcile-apply` es un comando aparte que también empieza con una vista previa.
4. Revisa celdas, valores anteriores/nuevos e integridad antes de plantearte un apply.
5. Una escritura sólo procede con política `confirm_each_external`, el hash exacto del plan aprobado, autorización vigente y verificación de lectura posterior.

**Después de autenticarte y elegir una hoja privada, copia en el chat:**

> Quiero comprobar acceso de sólo lectura a una hoja de cálculo. Usa únicamente el ID que indique en mi entorno privado y el rango <nombre de pestaña y pocas celdas, por ejemplo Vacantes!A1:C3>. Lee ese rango con `sheets-read` y dime si los encabezados coinciden con lo esperado. No escribas, no sincronices con mi tracker y no muestres el ID en el resumen.

**Cómo saber que funcionó:** compara la pestaña y los encabezados devueltos con los que ves en la hoja. Si no coinciden, revisa cuenta, archivo y rango antes de continuar. Poder leer un rango no convierte la hoja en tu tracker principal ni autoriza escrituras.

#### Si decides no conectarlo

- El tracker local privado sigue siendo suficiente para organizar oportunidades y acciones propuestas.
- Puedes actualizar una hoja manualmente después de revisar un resultado o utilizar otro registro propio.
- El costo es operativo: no habrá consulta/reconciliación asistida y necesitarás una rutina manual para evitar divergencias.

**Para dejar de usarlo.** Deja de usar los comandos contra esa hoja y elige dónde seguirás registrando tus oportunidades. No borres la hoja ni revoques una credencial compartida sin revisar qué otros usos dependen de ella.

**Resultado esperado.** Si la conectas, la hoja se usa como un registro explícito y verificable; si no, no bloquea una búsqueda ordenada.

## Solicita una mejora

1. [Busca en los issues de GitHub](https://github.com/ricardo588/career-copilot/issues?q=is%3Aissue). Si ya hay una solicitud parecida, agrega tu caso ahí en vez de abrir un duplicado.
2. [Abre el formulario de mejoras](https://github.com/ricardo588/career-copilot/issues/new?template=feature-request.yml) con tu cuenta de GitHub. En español o inglés, explica qué intentabas hacer, qué te lo impidió y qué te ayudaría. El asistente que usas y la versión son opcionales.
3. Revisa el texto y envíalo tú. **Los issues son públicos:** usa un ejemplo ficticio o anonimizado, no tu CV, correos de reclutadores, datos del tracker, credenciales ni enlaces privados. Career Copilot puede ayudarte a redactar el texto, pero no lo publica por ti. Enviar la solicitud no implica que se vaya a implementar.