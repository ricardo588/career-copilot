# Career Copilot 0.22.0 — local CV readability check

Spanish version: [docs/es/ROADMAP-0.22.0.md](es/ROADMAP-0.22.0.md).

This release adds a standalone, bilingual readability check for an authorized CV inside your private workspace. Run it from `skills/career-copilot` without supplying a vacancy or requirements matrix:

```bash
python3 -B scripts/cv_format.py --workspace "$WORKSPACE" --cv cv-final.docx --lang en
```

The report separates recognized headings in extraction order, observed DOCX layout, heuristic signals, and unverified cases. It supports Markdown, plain text, DOCX, and PDF with local `pdftotext` or `pypdf`. It does not run OCR, return CV excerpts, modify the original, upload the file or score ATS compatibility. An optional new JSON report stays in the private workspace.

See the [user guide](USER-GUIDE.md) and the [technical reference](../skills/career-copilot/references/requirement-matrix-and-cv-review.md#standalone-local-format-check). Review against a specific vacancy is still a separate workflow. No marketplace, ChatGPT or private-profile updates are part of this release.