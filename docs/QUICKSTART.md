<a name="hermes-agent-quickstart"></a>

# Advanced reference: importing and acquiring vacancies

[Versión en español](es/QUICKSTART.md)

For your first real search, follow the [step-by-step user guide](USER-GUIDE.md). This page retains the CSV contract and the explicit public-feed workflow.

## Install

Start with the [default installation prompt](INSTALL.md#default-install-with-a-prompt), or choose an [alternative method](INSTALL.md#alternative-installation-methods).

## Initialize private state

Follow the [private workspace steps](USER-GUIDE.md#4-set-up-your-private-workspace).

## Run conversational onboarding

See [onboarding and the base CV](USER-GUIDE.md#5-review-or-create-your-base-cv).

## Import a private vacancy export (read only)

If the person explicitly provides a private JSON or CSV export from a selected portal, shortlist it without contacting the portal or changing the tracker. CSV support is a complete, versioned local mapping contract, not a claim that any vendor's export format is supported.

### Supported CSV contract

The following case-insensitive headers are normalized by replacing `_` and `-` with spaces and collapsing whitespace. Required internal fields are `source`, `company`, `role`, `location`, `canonical_url` and `date_posted`; the other fields are optional and become empty strings when absent.

| Internal field | Accepted CSV headers |
| --- | --- |
| `source` | `Source`, `Portal`, `Job Portal` |
| `company` | `Company`, `Company Name`, `Employer`, `Employer Name` |
| `role` | `Role`, `Title`, `Job Title`, `Position`, `Position Title` |
| `location` | `Location`, `Job Location`, `City` |
| `canonical_url` | `Canonical URL`, `URL`, `Job URL`, `Job Link`, `Posting URL` |
| `date_posted` | `Date Posted`, `Posted Date`, `Posting Date`, `Date` |
| `work_mode` | `Work Mode`, `Workplace Type` |
| `employment_type` | `Employment Type`, `Job Type` |
| `external_job_id` | `External Job ID`, `Job ID`, `Requisition ID` |

Supported source-label normalization is: `LinkedIn`/`LinkedIn Jobs` → `linkedin`; `OCC Mundial`/`OCC.com.mx` → `occ_mundial`; `Computrabajo` → `computrabajo`; `Hireline` → `hireline`; `Get on Board` → `get_on_board`; `We Work Remotely` → `we_work_remotely`; `Upwork` → `upwork`; `Behance` → `behance`; `The Ladders` → `the_ladders`; `Official Company Sites` → `official_company_sites`; and `Official ATS` → `official_ats`. Any other source label becomes lowercase snake case (spaces become `_`) and must exactly match a portal selected in the private rules; otherwise the normal source-selection validation discards it. No source label authorizes a query or claims vendor-format support.

```bash
python3 "$SKILL_DIR/scripts/vacancy_discovery.py" \
  --profile "$WORKSPACE/profile.yaml" \
  --rules "$WORKSPACE/rules.yaml" \
  --import-file "$WORKSPACE/private-export.json" \
  --output "$WORKSPACE/private-shortlist.json" \
  --as-of 2026-09-07
```

The report preserves the declared role, seniority, industry, geography, work-mode and employment-type context for later evaluation. It does not infer a fit verdict and must remain in the private workspace.

## Acquire one explicit public ATS feed (read only)

Greenhouse Job Board and Lever Postings are the two supported source-specific public JSON adapters. They run only when you explicitly invoke the command with a candidate-confirmed board/site identifier and company label; they do not search providers, accept credentials, submit applications, contact people or change a tracker.

```bash
python3 "$SKILL_DIR/scripts/vacancy_acquisition.py" \
  --adapter greenhouse_public_board \
  --source-identifier '<CONFIRMED_BOARD_TOKEN>' \
  --company '<CONFIRMED_COMPANY_LABEL>' \
  --as-of <YYYY-MM-DD> \
  --output "$WORKSPACE/private-acquisition.json"
```

The report uses the same `vacancies` shape as the private import path. Greenhouse supplies `source_updated_on` (a provider update time), which the shortlist labels as its freshness basis; it is not a posting-date claim. Select `greenhouse_public_board` or `lever_public_postings` in private rules before importing it into a shortlist. Read [the acquisition and action contract](../skills/career-copilot/references/acquisition-and-actions.md) before use.

Audit catalog freshness locally without opening source URLs:

```bash
python3 "$SKILL_DIR/scripts/onboarding.py" --workspace "$WORKSPACE" \
  catalog-audit --as-of <YYYY-MM-DD> --max-age-days 90
```

## Run the safe synthetic demo

See [technical verification](DEMO.md).

## First real workflow

Continue with the [job-search workflow](USER-GUIDE.md#7-turn-your-experience-into-a-real-next-step).
