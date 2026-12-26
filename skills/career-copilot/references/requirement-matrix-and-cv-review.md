# Requirement matrix and opt-in CV review

## Requirement-to-evidence matrix

Build one private matrix per opportunity before relying on automated fit explanations, interview preparation or a CV review:

```bash
python3 scripts/requirement_matrix.py \
  --profile <PRIVATE_WORKSPACE>/profile.yaml \
  --vacancy <PRIVATE_VACANCY_JSON> \
  --stories <PRIVATE_WORKSPACE>/stories.jsonl \
  --output <PRIVATE_WORKSPACE>/applications/<opportunity>-requirement-matrix.json
```

The vacancy must contain its current `canonical_url`. Each job-relevant requirement is recorded with that cited source, an assessment (`direct`, `transferable`, `gap` or `unknown`), private evidence references and a follow-up action. `transferable` is explicitly analysis, **not** direct experience. A gap is an explicitly candidate-declared gap; an unknown has no verified evidence yet. Structured protected/non-job-relevant requirements are excluded and shown separately.

On refresh, retain the old matrix privately and pass it with `--prior`; changed canonical source content is exposed as `source_changed` while private evidence references remain traceable.

Use a compatible matrix when producing an evaluation/brief:

```bash
python3 scripts/pipeline.py \
  --profile <PRIVATE_WORKSPACE>/profile.yaml --rules <PRIVATE_WORKSPACE>/rules.yaml \
  --vacancy <PRIVATE_VACANCY_JSON> --as-of <YYYY-MM-DD> \
  --requirement-matrix <PRIVATE_MATRIX_JSON> --brief <PRIVATE_BRIEF.md>
```

The pipeline rejects a matrix whose canonical vacancy URL differs from the evaluated vacancy. The matrix is a source of references; it never authorizes copying facts into a tracker, CV or message.

## Local CV and ATS-safe review

For a specific vacancy, this review is explicitly opt-in and never modifies the source CV. It locally extracts `.txt`, `.md` and `.docx`; PDFs require a local `pdftotext` binary. It reports extraction quality, layout signals, date/title items for candidate review and contact-data signals. These are checks, not a universal ATS guarantee.

```bash
python3 scripts/cv_review.py \
  --cv <CANDIDATE_APPROVED_LOCAL_CV> \
  --matrix <PRIVATE_MATRIX_JSON> \
  --output <PRIVATE_WORKSPACE>/applications/<opportunity>-cv-review.json
```

The private report uses `0700/0600` permissions, keeps the original file untouched and presents candidate-review-only changes anchored in requirement-matrix evidence references. It does not estimate rejection rates, add template galleries, auto-rewrite content, or recommend keyword stuffing. Any real CV edit needs fresh, explicit candidate approval and must preserve truthful evidence.

## Standalone local format check

Use `python3.11`, or substitute a verified Python 3.11+ command. / Usa `python3.11` o sustitúyelo por un comando verificado de Python 3.11 o posterior.

Use this for a base CV or final export **without** a vacancy or matrix. Ask for permission to read the exact local file. From the skill directory:

```bash
python3.11 -B scripts/cv_format.py --workspace "$WORKSPACE" --cv cv-final.docx --lang en
# En español, con reporte opcional en una ruta JSON nueva:
python3.11 -B scripts/cv_format.py --workspace "$WORKSPACE" --cv cv-final.pdf --lang es --output formato-cv.json
```

- The workspace must already exist outside Git and the installed package. Provide `.txt`, `.md`, `.docx` or `.pdf` (up to 12 MiB) inside it. The optional `--output` must be a new `.json` path inside it, with an existing parent; it is created with private permissions. The command never changes the CV or overwrites an existing report. Without `--output`, it only prints the report.
- The report contains recognized section IDs in extraction order, counts and recommendations, not the original text, names, contact details or file paths. An unrecognized section is not necessarily absent. Check the order and critical details directly against your original. DOCX layout declarations are observations; repeated lines, separator patterns and short extraction are clues, not proof of a layout problem.
- PDFs use an already installed local `pdftotext` or, if unavailable, `pypdf` accessible to that Python. There is no install, OCR or network call. If no reader is installed, the file cannot be parsed, or no text is extracted, the report distinguishes these cases. PDFs exceeding the 30-page or output limits are not assessed. Use a local text export or your own local OCR for scans, then review it visually.
- This checks one local reader only; it does not certify an ATS, calculate a score or verify completeness. For evidence alignment with a job, use the preceding matrix review instead.
