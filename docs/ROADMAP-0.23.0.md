# Career Copilot 0.23.0 — Private career workflows

Spanish version: [docs/es/ROADMAP-0.23.0.md](es/ROADMAP-0.23.0.md).

## New since v0.22.0

- **Review a LinkedIn profile section locally (#55).** Review Headline, About, or the bullets of one historical Experience entry in English or Spanish. The tool assembles only exact wording you confirm and approve for sharing, displays its declared source, and lets you keep, accept for manual copying, or discard. It does not authenticate with LinkedIn, verify facts independently, save a draft, or change the profile.
- **Explore roles and resume a plan (#52).** Compare possible roles against evidence you provide and continue a local initial plan. A possible career direction is not a claim about your qualifications.
- **Export a reviewed base CV to DOCX (#53).** Create a new editable local copy of an approved Markdown CV after explicit confirmation. The exporter does not overwrite the source or another file, send the CV, or score it for ATS use.
- **Rehearse a behavioral question (#54, experimental).** Answer, handle a follow-up, and retry. The tool compares the exact excerpts you mark between attempts; it does not grade answers or judge their truth or relevance. No human usability evaluation was performed for this prototype.
- **Updated English and Spanish user guides (#51).** Clearer instructions for reviewing a base CV and preparing to use evidence in career workflows.

## Try LinkedIn profile review

From the `skills/career-copilot` directory in the downloaded release:

```bash
python3 -B scripts/linkedin_profile_review.py --section headline --lang en
```

Use `about` or `experience` instead of `headline` to review another section. Use a private terminal: scrollback may retain what you type and see. See the [user guide](USER-GUIDE.md) and the [workflow reference](../skills/career-copilot/references/linkedin-profile-review.md).

This is a release of the core on GitHub. It does not update separate marketplace or catalog pins, private installations, or the ChatGPT pilot.
