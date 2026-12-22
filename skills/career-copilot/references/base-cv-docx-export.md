# Export a reviewed base CV to DOCX

[English](#input-and-output) · [Español](#español)

This is a separate, manual local command. It creates an editable copy of the reviewed UTF-8 Markdown CV you name. It is available in `v0.23.0` or newer through `scripts/cv_export.py`; use a verified Python 3.11 or newer and a local POSIX filesystem that supports hard links. No onboarding, vacancy, model, Word installation, or network connection is required to export. Do not pass a CV as chat text.

## Input and output

Use an existing private directory outside Git and the installation, with source and destination relative to it. The input must be a `.md` you reviewed (up to 128 KiB), not the blank template. The output is a new `.docx` in an existing directory you own; no overwrites or symlinks. Supported Markdown: one paragraph per nonblank line, `#` title, `##`/`###` headings, `-`/`*` bullets, and non-nested `**bold**`/`*italic*`. Contacts and URLs are plain text; the export does not open or fetch links. Unsupported syntax such as Markdown links, HTML, tables, fenced blocks, numbered lists, block quotes, and bracketed placeholders is rejected, as are known drafting markers (e.g. `TODO` and `Nota interna`). Remove private notes and unresolved claims yourself: the command cannot recognize all sensitive or unapproved text. It does not rearrange, rewrite, or fact-check paragraphs. PDF conversion, redesign and job-specific variants are out of scope.

## Preview, confirm, and check

From the skill directory, set `WORKSPACE` to the absolute path of your existing private directory and `LANGUAGE` to `en` or `es`; substitute your own relative file names. Use `python3.11` below or your verified Python 3.11+ command:

```sh
python3.11 -B scripts/cv_export.py --workspace "$WORKSPACE" --cv cv-base.md --output cv-editable.docx --lang "$LANGUAGE"
```

This validates the source and shows the paths and paragraph count without printing the text or writing a file. After reviewing the exact Markdown file yourself, add `--write` to the same command and type `EXPORT` when prompted (`--lang es` uses `EXPORTAR`). The command checks the source bytes and workspace and destination identities again before writing; if they change, review again. A pipe is not accepted for the approval. The DOCX has one column, native editable paragraphs, headings and bullets; it is created with owner-only permissions (`0600`) and read back after writing. Editing or copying it later can change that document and its permissions. This is not encryption and will not prevent a folder from syncing.

Open the new file in your editor before sharing it. Check visual layout, spelling, dates, titles, outcomes, and contact details, and optionally run the [local format check](requirement-matrix-and-cv-review.md#standalone-local-format-check). Neither the export nor the format check certifies ATS compatibility. The original Markdown, profile, story bank and tracker are not changed, and the DOCX is not sent.

## Español

Este paso local y manual crea una copia DOCX editable del Markdown UTF-8 que tú revisaste. Desde `v0.23.0` con Python 3.11 o posterior, en un sistema de archivos POSIX que admita enlaces duros; no requiere Word, modelo, red, vacante ni configuración inicial. No pegues el CV en el chat.

1. Dentro de tu carpeta privada existente fuera de Git y de la instalación, elige un `.md` revisado (máximo 128 KiB) y un destino `.docx` **nuevo**. Ambas rutas son relativas a esa carpeta; el subdirectorio de salida debe existir y no puede ser un enlace simbólico. Usa un párrafo por línea, títulos `#`, `##`, `###`, viñetas `-` o `*`, y negrita o cursiva simples sin anidar. Deja contactos y direcciones web como texto; no uses enlaces de Markdown, tablas, HTML, bloques de código, listas numeradas, citas ni marcadores. Elimina notas internas y afirmaciones pendientes: el exportador no detecta todos los datos privados ni verifica los hechos.
2. Desde el directorio del skill, asigna a `WORKSPACE` la ruta absoluta de la carpeta, a `LANGUAGE` el valor `es`, y ejecuta la [vista previa](#preview-confirm-and-check) con tus nombres de archivo. Revisa las rutas y el conteo de párrafos. No muestra el contenido ni crea un archivo. Si el formato no se admite, corrige una copia del Markdown; si el destino ya existe, elige otro nombre.
3. Si quieres guardar exactamente esa copia, repite con `--write` y escribe `EXPORTAR` cuando la terminal te lo pida. No uses una tubería para responder. Si cambian el archivo revisado o las rutas antes de guardar, vuelve a revisar. Se verifica el DOCX guardado con permisos `0600`; eso no cifra ni impide que una carpeta se sincronice. Abre el archivo en tu editor y comprueba texto, fechas, cargos, resultados y diseño. El original, perfil, banco de historias y tracker quedan intactos. No se envía ni convierte a PDF ni garantiza compatibilidad con un ATS.
