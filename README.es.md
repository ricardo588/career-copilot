# Career Copilot

<p align="center">
  <img src="assets/career-copilot-wordmark.png" alt="Career Copilot" width="800">
</p>

Versión original en inglés: [README.md](README.md).

Operaciones de búsqueda de empleo local-first y centradas en la privacidad para hosts de agentes de IA. Hermes Agent completó una verificación local aislada de lifecycle. Claude Code tiene un generador de marketplace local comprobado por hashes, pero no evidencia local de lifecycle por falta del CLI; OpenClaw queda pendiente porque su CLI instalado sólo expone un instalador por slug de ClawHub. ChatGPT cuenta con un paquete sólo de guía. Consulta [hosts de agentes y portabilidad](docs/es/AGENT-HOSTS.md).

## Cómo ayuda Career Copilot en tu búsqueda de empleo

Career Copilot convierte una búsqueda de empleo dispersa y de alto impacto en un sistema privado y revisable. Te ayuda a aclarar qué buscas, preservar evidencia de cada oportunidad, comparar requisitos contra experiencia confirmada y preparar materiales personalizados sin tratar suposiciones como hechos.

Mantiene a la persona en control: separa información confirmada, hipótesis y borradores; conserva el workspace privado fuera del repositorio; y no ejecuta acciones externas por defecto. En vez de postular, contactar personas o cambiar un tracker en silencio, prepara la investigación, material de decisión y borradores exactos para que los revises y apruebes.

Úsalo para retomar una búsqueda larga sin perder contexto, identificar qué falta por verificar, prepararte para conversaciones y entrevistas, y aprender de cada ciclo, ya sea con Hermes, Claude Code, OpenClaw u otro host local soportado. ChatGPT puede guiar el mismo proceso, pero no ejecuta tus flujos locales.

## Capacidades

- Incorporación conversacional reanudable con puntos de control privados
- Incorporación basada en CV que extrae localmente la información admitida y pide al usuario confirmar o corregirla
- Empresas objetivo opcionales y sugerencias transparentes, editables por el usuario, de cobertura de portales según familia de puesto, seniority, industria, geografía elegible, modalidad y tipo de empleo declarados
- Generación privada y de sólo lectura de shortlists desde exportaciones JSON/CSV de vacantes, con validación de fuente seleccionada, frescura y URL canónica; nunca consulta un portal ni cambia un tracker
- Evaluación de vacantes específica por candidato con evidencia verificada
- Matrices con cita de requisito-a-evidencia por oportunidad, más revisión local opcional del CV
- Empresas objetivo privadas y respaldadas por evidencia con relojes independientes de frescura para empresa y Human Path
- Revisión semanal de campaña, configurable y de solo lectura, con borradores, aprobaciones, intentos, resultados y aprendizaje diferenciados
- Banco privado de historias estructuradas con procedencia, desconocidos explícitos y vistas reutilizables para evaluación, entrevistas y CV
- Criterios de carrera opcionales y narrativa de salida aprobada por el candidato, manteniendo separados hechos, interpretaciones y preferencias
- Investigación Human Path para contactos actuales, reclutador/publicador y responsable de contratación
- Inteligencia relacional estructurada con rol, influencia, fortaleza, frescura de la evidencia y autorización independiente
- Reconexión selectiva con lazos débiles, tope privado por ciclo, contexto relacional y sin pedir empleo/referido en el primer borrador
- Posicionamiento basado en evidencia: alcance, acción de liderazgo y resultado confirmado
- Registros de preparación y resultado de reuniones informativas, y debriefs posteriores a entrevistas con separación de hechos y solo borrador para seguimiento
- Registros privados de ofertas, comparación de paquete total con fecha de origen y borradores de negociación con límites exactos de autorización
- Inteligencia sobre entrevistadores a partir de hechos obtenidos, manteniendo separadas las hipótesis
- Dedupe canónico y seguimiento local en CSV
- Relojes independientes de verificación de vacantes y Human Path, con migración conservadora de legados
- Demo sintética de perfil → vacante → tracker → entrevista
- Adaptadores opcionales con modo dry-run primero para Google Sheets, Gmail y Obsidian
- `draft_only` por defecto, opt-in explícito `confirm_each_external` y perfiles bloqueables
- Guardrails explícitos para mensajes, postulaciones y acciones públicas
- Pruebas automáticas de privacidad, instalación y funcionamiento

## Modelo de privacidad

El repositorio contiene solo metodología, plantillas vacías, scripts deterministas y fixtures sintéticos. Los CV, bancos de historias, preferencias de carrera, contactos, compensación, correos, memorias, sesiones, credenciales, identificadores y trackers reales pertenecen al espacio de trabajo privado de cada instalador y nunca se comprometen al repositorio.

No exportes un perfil personal de un host para distribuir este proyecto. El repositorio sólo distribuye el núcleo portable y adaptadores de host; la distribución de perfil Hermes es un adaptador opcional.

## Documentación

- [Installation](docs/INSTALL.md) — referencia completa de CLI
- [Non-technical quickstart](QUICKSTART_NONTECH.md) — línea única, archivo .command para macOS, guía paso a paso
- [Quickstart](docs/QUICKSTART.md) — quickstart para desarrolladores
- [Synthetic demo](docs/DEMO.md)
- [Optional adapters](docs/ADAPTERS.md)
- [Privacy and threat model](docs/PRIVACY.md)
- [Paquete de plugin para Hermes Marketplace](docs/es/PLUGIN_MARKETPLACE.md)
- [Troubleshooting](docs/TROUBLESHOOTING.md)

### En español

- [Instalación](docs/es/INSTALL.md)
- [Hosts de agentes y portabilidad](docs/es/AGENT-HOSTS.md) — límites y modelo de configuración por host
- [Guía rápida para no técnicos](QUICKSTART_NONTECH.es.md)
- [Inicio rápido](docs/es/QUICKSTART.md)
- [Demo sintética](docs/es/DEMO.md)
- [Adaptadores opcionales](docs/es/ADAPTERS.md)
- [Privacidad y modelo de amenazas](docs/es/PRIVACY.md)
- [Solución de problemas](docs/es/TROUBLESHOOTING.md)
- [Diseño de Proyección opcional a Kanban de Obsidian 0.9](docs/es/ROADMAP-0.9.md)
- [Diseño de Onboarding estratégico 0.9.1](docs/es/ROADMAP-0.9.1.md)
- [Diseño de Descubrimiento privado de vacantes 0.10.0](docs/es/ROADMAP-0.10.0.md)
- [Diseño de Evidencia del catálogo de portales 0.10.1](docs/es/ROADMAP-0.10.1.md)
- [Roadmap de alcance integrado de adquisición segura 0.11.0](docs/es/ROADMAP-0.11.0.md)
- [Roadmap de skills portables y selección de proveedores 0.12.0](docs/es/ROADMAP-0.12.0.md)
- [Nota de release: distribución como skill comunitario 0.15.0](docs/es/ROADMAP-0.15.0.md)
- [Release de compatibilidad de ruta de skill para Hermes 0.18.0](docs/es/ROADMAP-0.18.0.md)
- [Release de preparación para directorio Marketplace de Claude Code 0.19.0](docs/es/ROADMAP-0.19.0.md)
- [Catálogo versionado de cobertura de portales](skills/career-copilot/references/portal-catalog.es.md)
- [Contrato de adquisición explícita y acciones](skills/career-copilot/references/acquisition-and-actions.es.md)
- [Diseño de Triage transaccional Gmail 0.8](docs/es/ROADMAP-0.8.md)
- [Diseño de Operational Tracker 0.7](docs/es/ROADMAP-0.7.md)

## Skill comunitario, plugin Marketplace y perfil completo de Hermes

Career Copilot tiene tres rutas de distribución distintas para Hermes. No son intercambiables:

| Ruta | Qué instala | Uso previsto |
|---|---|---|
| **Skill comunitario** | Solo `career-copilot` y sus archivos de soporte necesarios. | Para quien ya tiene Hermes y quiere incorporar la capacidad manualmente. |
| **Plugin Marketplace** | El mismo árbol `skills/career-copilot/` dentro de un paquete portable Agent Plugins v1. | Ruta opcional de descubrimiento curado después de una admisión independiente al catálogo. |
| **Distribución de perfil** | Un perfil aislado completo con `SOUL.md`, configuración, el skill y documentación. | Para quien quiere Career Copilot preparado como su propio perfil de Hermes. |

Instala el skill comunitario en una configuración existente de Hermes:

```bash
hermes skills install \
  skills-sh/ricardo588/career-copilot/skills/career-copilot
```

Instala la distribución de perfil completo:

```bash
hermes profile install github.com/ricardo588/career-copilot \
  --name career-copilot \
  --alias
```

En ambas rutas, conserva el workspace de cada candidato como privado y fuera de este repositorio y del perfil distribuido. El modo de acciones externas inicia en `draft_only`: Career Copilot no postula, envía mensajes, contacta personas, publica contenido ni muta un pipeline real automáticamente. Las integraciones con Google Sheets, Gmail y Obsidian son opcionales y requieren configuración y autorización de la persona usuaria. El paquete portable de Marketplace no tiene un setting de workspace inyectado: la persona usuaria o el host debe proporcionar y confirmar una ruta privada explícita antes de bootstrap u onboarding; instalarlo o habilitarlo nunca crea una. `config.yaml` aplica solo a la ruta de perfil completo.

El paquete portable de Marketplace está implementado localmente y es revisable en la versión 0.19.0, pero todavía no es una ficha aprobada ni descubrible de Marketplace. Si y solo si una entrada de catálogo se admite posteriormente, sus comandos de ciclo de vida serán `hermes plugins install career-copilot`, `hermes plugins enable career-copilot`, `hermes plugins disable career-copilot` y `hermes plugins remove career-copilot`. Consulta [detalles del paquete Marketplace](docs/es/PLUGIN_MARKETPLACE.md).

`skills.sh.json` aporta metadata de categorías si un directorio indexa el skill; no establece ni promete una ficha oficial de Marketplace. El indexado y la búsqueda dependen del proveedor del directorio y no se garantizan solo porque este repositorio sea público.

### Lista de verificación para una futura solicitud de indexación

Antes de solicitar indexación a un directorio, verifica localmente:

- URL pública del repositorio: `https://github.com/ricardo588/career-copilot`
- Identificador exacto del skill: `skills-sh/ricardo588/career-copilot/skills/career-copilot`
- Versión/tag previsto: `0.19.0`
- Licencia: Apache-2.0 en `LICENSE`, `SKILL.md` y `skills.sh.json`
- Comandos de validación: `python3 -m json.tool skills.sh.json`, `python3 scripts/validate_bundle.py`, `python3 -m unittest discover -s tests -v` y `python3 skills/career-copilot/scripts/privacy_scan.py .`
- Disclosure de privacidad: el workspace de candidato permanece privado, fuera del repositorio y del perfil; las acciones externas inician en `draft_only` y requieren autorización de la persona usuaria.

## Instaladores de Hermes (para usuarios finales)

| Método | Archivo | Ideal para |
|--------|---------|------------|
| **Línea única (Linux/macOS/WSL)** | [`install.sh`](install.sh) | Personas cómodas con Terminal |
| **Doble clic (macOS)** | [`Install_Career_Copilot.command`](Install_Career_Copilot.command) | Sin experiencia de terminal |
| **Guía paso a paso** | [`QUICKSTART_NONTECH.md`](QUICKSTART_NONTECH.md) | Quien prefiera leer primero |

Estos instaladores específicos de Hermes son para la ruta de perfil completo: crean un perfil aislado de Hermes, un espacio de trabajo privado (`~/Documents/CareerCopilot/` con permisos `0700/0600`) y arrancan la incorporación guiada. No describen la instalación o habilitación portable de Marketplace, que nunca crea un workspace. Para Claude Code, OpenClaw y ChatGPT, consulta [hosts de agentes y portabilidad](docs/es/AGENT-HOSTS.md); no ejecutes comandos de Hermes como si instalaran el skill en otros hosts. Las acciones externas están bloqueadas por defecto en `draft_only`; otros usuarios pueden optar explícitamente por `confirm_each_external`.

## Desarrollo local

Requisitos del núcleo portable: Git y Python 3.11 o superior. Hermes Agent 0.20.0 o superior se requiere sólo para el adaptador Hermes y su verificación de instalación de perfil.

```bash
python3 scripts/validate_bundle.py
python3 -m unittest discover -s tests -v
hermes profile install . --name career-copilot-test
```

Ejecuta la demo de extremo a extremo sin cuentas reales:

```bash
OUTPUT_DIR="$(mktemp -d)/career-copilot-demo"
python3 skills/career-copilot/scripts/run_synthetic_demo.py --output-dir "$OUTPUT_DIR"
```

## Estado actual

La versión 0.15.0 hace explícita y verificable la ruta pública del skill comunitario sin cambiar el modelo de ejecución de Career Copilot: su metadata ahora declara Apache-2.0 y la documentación diferencia el skill portable de la distribución completa de perfil Hermes. No afirma una ficha oficial de Marketplace, no agrega un plugin, no habilita acciones externas automáticas ni mueve workspaces de candidato al repositorio. La versión 0.14.0 agrega un importador local y read-only de pistas desde export de conexiones de LinkedIn que emite JSON a stdout, nunca escribe un artefacto y separa descubrimiento, revisión de identidad, verificación de empleo actual y permiso de contacto. La versión 0.13.0 agrega captura STAR guiada read-only con frontera de confirmación explícita e intake de logística de entrevista que conserva hechos confirmados, hipótesis y desconocidos antes de los flujos existentes de investigación/brief. La capacidad planeada de export de conexiones de LinkedIn a Human Path queda explícitamente diferida. La versión 0.12.1 corrige la documentación para presentar el núcleo portable como producto y Hermes como un adaptador ejecutable opcional. La versión 0.12.0 agrega un contrato portable para Hermes, Claude Code y OpenClaw, más un paquete de guía sin ejecución local para ChatGPT. También agrega selección determinista y local de proveedores para México, Latinoamérica, Estados Unidos y trabajo remoto. Greenhouse y Lever siguen siendo las únicas lecturas públicas integradas y explícitas; toda otra recomendación es sólo guía de cobertura, nunca un ranking de mercado ni una afirmación de vacantes vigentes. La versión 0.11.0 agrega adquisición pública explícita y de sólo lectura para feeds Greenhouse y Lever confirmados por la persona candidata, frescura normalizada por proveedor, auditoría local de frescura del catálogo y planes de acciones externas sólo como borrador. Valida rutas privadas de salida antes de cualquier GET, rechaza redirecciones y acepta únicamente URLs de páginas de vacante alojadas por proveedores documentados; nunca busca, autentica, sigue URLs de postulación, postula, escribe el tracker ni contacta personas. Conserva la evidencia fechada del catálogo de portales v0.10.1. Conserva el triage transaccional Gmail y la proyección opcional y local a Kanban de Obsidian de v0.9.0. Amplía el onboarding estratégico de v0.9.1 con sugerencias transparentes y editables por la persona de cobertura de portales, derivadas de familia de puesto, seniority, industria, geografía elegible, modalidad y tipo de empleo declarados. El catálogo local es una heurística de cobertura, no un ranking vigente de desempeño de mercado; su evidencia fechada y límite de mantenimiento se publican en el [catálogo versionado de cobertura de portales](skills/career-copilot/references/portal-catalog.es.md). También introduce shortlists privados y de sólo lectura desde exportaciones JSON/CSV de vacantes: acepta sólo un archivo local proporcionado explícitamente, normaliza localmente encabezados CSV y etiquetas de fuente documentados, valida fuentes seleccionadas por la persona, frescura de publicación y URLs canónicas, elimina duplicados canónicos y conserva el contexto del candidato para evaluación posterior sin declarar un encaje. No consulta portales, obtiene vacantes vigentes, escribe el tracker, postula, contacta personas ni ejecuta acciones externas. Las elecciones de empresa/portal y los reportes shortlist permanecen privados. Cualquier mutación de Obsidian sigue requiriendo `confirm_each_external`, hash vigente de un plan revisado, auditoría en workspace privado, prelectura vigente, escritura atómica y readback verificado. Los adaptadores Google requieren un CLI `gws` compatible, instalado y autenticado por separado.

Con licencia Apache-2.0; consulta [LICENSE](LICENSE).
