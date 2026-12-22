# Empresas objetivo privadas y respaldadas por evidencia

[English](#english) · [Español](#español)

## English

Use this private registry to keep a list of companies worth researching. A preference isn't evidence that a company fits or has an opening. Each current signal needs a source URL and check date; review company evidence and contact clues independently. Keep unnamed clients `unknown` or `confidential`. A clue doesn't authorize contacting anyone.

Copy the fictional JSON below to a file outside Git and replace the data with information you can support. Read the exact record and destination first. From the installed skill directory, use the `--upsert` command below to create or update it locally, then use `--review` to verify it appears and see what needs a new check. `--upsert` and `--archive` write to the private registry immediately; they are not previews. To stop following a company, set `COMPANY_ID` to the exact `id` returned when saving the company and use it with `--archive` and a reason; this preserves the history. If a path is rejected, use a regular private directory outside Git and the installation; do not loosen permissions. The commands neither fetch evidence nor authorize contact.

## Español

Usa este flujo para sostener una lista de organizaciones a investigar. El registro vive **solamente** en el workspace privado; nunca copies CVs, contactos, señales ni el JSON resultante al repositorio.

## Principios

- El interés por una empresa es una **preferencia declarada por la persona candidata**, no una afirmación de que la empresa sea buena, esté contratando o sea adecuada.
- Toda señal actual requiere `summary`, URL de fuente y `checked_at` explícito.
- La frescura de señales de la empresa y la de Human Paths se revisa con relojes independientes.
- Investigación, relaciones o señales no autorizan contacto, referidos ni aplicaciones. El registro siempre persiste `contact_authorization: not_granted_by_research`.
- Un cliente no identificado debe registrarse como `unknown` o `confidential`; no se adivina el nombre.
- Las actualizaciones agregan fuentes y conservan las señales históricas. Archivar no borra evidencia.

## Ejemplo de entrada privada

Guarda, fuera de Git, por ejemplo como `~/Documents/CareerCopilot/targets/acme-input.json`:

```json
{
  "company": "Acme Holdings",
  "role_families": ["Program Delivery", "PMO"],
  "candidate_preference": {
    "statement": "Quiero explorar roles de transformación empresarial aquí.",
    "declared_at": "2026-09-01"
  },
  "current_signals": [{
    "summary": "La página oficial de carreras lista roles de liderazgo de transformación.",
    "source_url": "https://careers.example.com/",
    "checked_at": "2026-09-01"
  }],
  "human_paths": [{
    "summary": "No se encontró un contacto confiable en la red propiedad de la persona candidata.",
    "source_url": "https://network.example.com/search",
    "checked_at": "2026-09-01",
    "status": "none_found"
  }],
  "relevant_units": ["Enterprise Technology"],
  "risks": ["La necesidad de contratación actual no está confirmada."],
  "questions": ["¿Qué unidad es responsable del portafolio de transformación?"],
  "next_research_action": "Verificar familias de puestos vigentes en el sitio oficial."
}
```

Para un cliente anónimo, no uses un nombre inventado:

```json
{
  "company": "",
  "client_identity": {"status": "confidential", "reason": "La reclutadora no reveló al cliente."}
}
```

Completa los demás campos requeridos como en el ejemplo anterior.

## Comandos

Ejecuta desde el directorio instalado del skill con Python 3.11 o posterior. Revisa el registro y destino exactos antes de ejecutar: `--upsert` y `--archive` escriben de inmediato en el registro local; no son vistas previas. Con `--review` verifica si el registro quedó activo y si hay evidencia que debes revisar. Si se rechaza una ruta, usa una carpeta privada normal fuera de Git y de la instalación, sin reducir sus permisos.

Crear o refrescar el registro privado:

```bash
python3.11 -B scripts/target_companies.py \
  --registry ~/Documents/CareerCopilot/targets/companies.json \
  --upsert ~/Documents/CareerCopilot/targets/acme-input.json \
  --as-of 2026-09-01
```

Revisar frescura sin modificar el registro. Los umbrales son independientes y explícitos:

```bash
python3.11 -B scripts/target_companies.py \
  --registry ~/Documents/CareerCopilot/targets/companies.json \
  --review --as-of 2026-09-15 \
  --company-stale-after-days 14 \
  --human-path-stale-after-days 7
```

Archivar una empresa conservando toda la evidencia previa:

```bash
python3.11 -B scripts/target_companies.py \
  --registry ~/Documents/CareerCopilot/targets/companies.json \
  --archive "$COMPANY_ID" \
  --reason "Cambio de foco declarado por la persona candidata." \
  --as-of 2026-09-15
```

Asigna a `COMPANY_ID` el valor de `id` devuelto al guardar la empresa, no su nombre ni el ID de una vacante. Las escrituras verifican que el destino esté fuera de Git, no use symlinks y aplique permisos `0700` al directorio y `0600` al archivo.
