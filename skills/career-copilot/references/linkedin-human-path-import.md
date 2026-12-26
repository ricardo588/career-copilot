# LinkedIn connections export to Human Path (read-only)

[English](#english) · [Español](#español)

## English

Use this local review if you have a LinkedIn connections export and a specific vacancy. It does not request a new export, authenticate, or search LinkedIn. Choose an existing private directory outside Git and the installed skill. Prepare a minimal CSV with `First Name`, `Last Name` and `Company`; `Position` and `Connected On` are optional. Remove other columns from the private working copy. The vacancy JSON needs `company`; if you add `recruiter`, supply its `name` to narrow the match. Both files must be regular files inside the chosen workspace, not symbolic links.

Run the shared example below from the skill directory with Python 3.11 or later. `matches` lists clues; even a match is `needs_identity_review`, with employment `unverified` and contact `not_granted`. An empty list means this export didn't match the vacancy; continue without a contact rather than guessing. If the export is rejected, check exact headers and paths. The script prints its result, does not save it, and never contacts anyone. Only keep an optional copy in your private workspace.

## Español

Usa esta revisión local si ya tienes una exportación de contactos de LinkedIn y una vacante concreta. No descarga nada, no inicia sesión ni busca en LinkedIn. Elige una carpeta privada existente fuera de Git y del skill instalado. Prepara una copia del CSV con las columnas exactas `First Name`, `Last Name` y `Company`; `Position` y `Connected On` son opcionales. Quita las demás columnas de la copia privada. El JSON de la vacante necesita `company`; si incluyes `recruiter`, indica su `name` para acotar la búsqueda. Ambos archivos deben ser normales, dentro de la carpeta elegida y sin enlaces simbólicos.

Desde el skill instalado, ejecuta el ejemplo común con Python 3.11 o posterior. `matches` lista pistas: aun si hay coincidencia, falta revisar la identidad (`needs_identity_review`), el empleo actual no está verificado (`unverified`) y no hay autorización de contacto (`not_granted`). Una lista vacía sólo significa que esta exportación no coincidió; sigue sin contacto en vez de adivinar. Si se rechaza el CSV, revisa encabezados y rutas exactas. El comando imprime la vista, no la guarda ni contacta; si conservas una copia, mantenla privada.

## Example / Ejemplo

Set `WORKSPACE` to the absolute path of an empty private test directory you created first. Then run this example from the installed skill directory. / Asigna a `WORKSPACE` la ruta absoluta de una carpeta privada de prueba que ya hayas creado y que esté vacía. Ejecuta el ejemplo desde el directorio del skill instalado.

```bash
cp -n examples/synthetic/linkedin-connections.csv "$WORKSPACE/connections.csv"
cp -n examples/synthetic/linkedin-vacancy.json "$WORKSPACE/vacancy.json"
python3.11 -B scripts/linkedin_human_path_import.py \
  --workspace "$WORKSPACE" --export "$WORKSPACE/connections.csv" \
  --vacancy "$WORKSPACE/vacancy.json"
```

The `cp -n` lines stage fictional files without replacing existing files; for your own review, skip them and point to your chosen inputs. The script itself has no output-file option. / Las líneas `cp -n` copian ejemplos sin sustituir archivos existentes; para revisar datos propios, omítelas y usa las rutas elegidas. El script no tiene opción para guardar la salida.
