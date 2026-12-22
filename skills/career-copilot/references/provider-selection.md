# Provider selection

[Usage](#usage) · [Español](#español)

`provider_selection.py` is a deterministic local selector. It consumes explicit private profile/rules JSON and writes one private JSON report. It does not open a provider, discover identifiers, use a browser, authenticate, modify a tracker or perform an external action.

## Coverage scope

The initial registry covers declared Mexico, Latin America, United States and remote-work conditions. It distinguishes:

- `integrated_read_only`: Greenhouse Job Board and Lever Postings have separately constrained public GET adapters. A candidate-confirmed board/site identifier and an explicit command are still required.
- `coverage_only`: a provider may be a manual-review suggestion but has no executable acquisition path.

A recommendation is coverage guidance, not a market ranking or evidence that a vacancy is current.

## Usage

Use this before choosing a source, not to discover vacancies. From the installed skill directory, use Python 3.11 or later. Set `WORKSPACE` to the absolute path of an empty private test directory you created first. The copy steps stage two fictional inputs without replacing files. For real use, omit them and supply the private JSON profile and rules files you selected.

```bash
cp -n examples/synthetic/profile.json "$WORKSPACE/profile.json"
cp -n examples/synthetic/rules.json "$WORKSPACE/rules.json"
python3.11 -B scripts/provider_selection.py \
  --workspace "$WORKSPACE" --profile "$WORKSPACE/profile.json" \
  --rules "$WORKSPACE/rules.json" --output "$WORKSPACE/provider-selection.json"
```

Inputs and output must be inside the explicit existing private workspace, which must be outside the distribution and every Git repository. Inputs are read-only; existing outputs are refused. The writer is descriptor-anchored and rejects symlinked paths.

Open `provider-selection.json` and distinguish `integrated_read_only` from `coverage_only`. This file lists possible sources; no provider has been contacted and no tracker changed. To rerun, name a new output file. If you have no supported source, check a career site or bring a posting manually. A public feed read, even with a supported adapter, is a separate choice with a confirmed board ID.

## Adding a provider

Do not add a network adapter only by inserting metadata. An executable provider needs a separately reviewed public contract, synthetic fixture, identifier and URL validation, no-redirect/network guard, focused tests and paired EN/ES documentation. Until then, use `coverage_only`.

## Español

Úsalo para decidir dónde buscar, no para descubrir vacantes. Considera las regiones y modalidad que declaraste (México, Latinoamérica, Estados Unidos y remoto), sin prometer cobertura completa. Desde el directorio del skill instalado, usa Python 3.11 o posterior. Asigna `WORKSPACE` a la ruta absoluta de una carpeta privada de prueba, existente y vacía, y ejecuta el [ejemplo compartido](#usage). Las dos primeras líneas copian datos ficticios sin sustituir tus archivos. Para usar tus datos, omítelas e indica tu perfil y reglas en JSON dentro de la carpeta privada fuera de Git y de la instalación.

Abre `provider-selection.json`: `integrated_read_only` indica que Greenhouse o Lever tienen una ruta de lectura pública, pero no se consultó ningún sitio; `coverage_only` sólo indica una sugerencia manual. Esto no es disponibilidad, ranking ni prueba de que una vacante siga abierta, y no cambia el tracker. Si falla porque ya existe una salida, usa un nombre nuevo; si rechaza una ruta, usa un archivo normal sin enlace simbólico dentro de tu carpeta. Para consultar una bolsa compatible necesitas identificarla y elegir el comando de lectura por separado. Si no hay ruta compatible, consulta el sitio manualmente o trae una vacante.
