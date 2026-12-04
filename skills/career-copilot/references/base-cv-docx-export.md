# Export a reviewed base CV to DOCX

This is a separate, manual local command. It creates an editable copy of the reviewed UTF-8 Markdown CV you name. It is not in `v0.22.0`. Use a checkout or installed copy of the skill that includes `scripts/cv_export.py`; the workflow uses Python 3 and a local POSIX filesystem that supports hard links. No onboarding, vacancy, model, Word installation, or network connection is required to export. Do not pass a CV as chat text.

## Input and output

Use an existing private directory outside Git and the installation, with source and destination relative to it. The input must be a `.md` you reviewed (up to 128 KiB), not the blank template. The output is a new `.docx` in an existing directory you own; no overwrites or symlinks. Supported Markdown: one paragraph per nonblank line, `#` title, `##`/`###` headings, `-`/`*` bullets, and non-nested `**bold**`/`*italic*`. Contacts and URLs are plain text; the export does not open or fetch links. Unsupported syntax such as Markdown links, HTML, tables, fenced blocks, numbered lists, block quotes, and bracketed placeholders is rejected, as are known drafting markers (e.g. `TODO` and `Nota interna`). Remove private notes and unresolved claims yourself: the command cannot recognize all sensitive or unapproved text. It does not rearrange, rewrite, or fact-check paragraphs. PDF conversion, redesign and job-specific variants are out of scope.

## Preview, confirm, and check

From the skill directory, set `WORKSPACE` to the absolute path of your existing private directory and substitute your own relative file names:

```sh
python3 -B scripts/cv_export.py --workspace "$WORKSPACE" --cv cv-base.md --output cv-editable.docx --lang en
```

This validates the source and shows the paths and paragraph count without printing the text or writing a file. After reviewing the exact Markdown file yourself, add `--write` to the same command and type `EXPORT` when prompted (`--lang es` uses `EXPORTAR`). The command checks the source bytes and workspace and destination identities again before writing; if they change, review again. A pipe is not accepted for the approval. The DOCX has one column, native editable paragraphs, headings and bullets; it is created with owner-only permissions (`0600`) and read back after writing. Editing or copying it later can change that document and its permissions. This is not encryption and will not prevent a folder from syncing.

Open the new file in your editor before sharing it. Check visual layout, spelling, dates, titles, outcomes, and contact details, and optionally run the [local format check](requirement-matrix-and-cv-review.md#standalone-local-format-check). Neither the export nor the format check certifies ATS compatibility. The original Markdown, profile, story bank and tracker are not changed, and the DOCX is not sent.
