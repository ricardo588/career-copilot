# Synthetic end-to-end demo

Versión en español: [docs/es/DEMO.md](es/DEMO.md).

The bundled scenario proves the local workflow without using a real candidate, employer, account or vacancy.

This is a maintainer smoke test. To work on your own search, follow the [user guide](USER-GUIDE.md); you do not need to run this test.

## Repository checks

From the root of the checkout, before running the demo:

```bash
python3 scripts/validate_bundle.py
python3 -m unittest discover -s tests -v
python3 skills/career-copilot/scripts/privacy_scan.py .
```

## Flow

1. Load a synthetic candidate profile and rules.
2. Load a synthetic open vacancy from a reserved `.test` URL.
3. Evaluate title, seniority, eligibility, freshness and evidence overlap.
4. Load a sourced synthetic Human Path with contact, recruiter and hiring manager.
5. Create one canonical tracker row with independent vacancy and Human Path verification clocks.
6. Re-run safely without creating a duplicate.
7. Load sourced interviewer facts plus explicitly labeled hypotheses.
8. Generate an interview brief using only declared evidence.
9. Add a synthetic next action and derive one read-only `follow_up_overdue` signal without changing tracker status during review.
10. Render a synthetic offer negotiation brief with source-dated package comparison and draft-only language.
11. Run a synthetic, read-only Gmail triage: explicit message → private evidence → idempotency ledger → tracker reconciliation proposal.
12. Preview one synthetic, local Obsidian Kanban card projection without writing a vault.
13. Record that zero external actions occurred.

## Run

From an installed Hermes profile:

```bash
SKILL_DIR="$HOME/.hermes/profiles/<PROFILE>/skills/career-copilot"
OUTPUT_DIR="$(mktemp -d)/career-copilot-demo"
python3 "$SKILL_DIR/scripts/run_synthetic_demo.py" --output-dir "$OUTPUT_DIR"
```

For another executable host, run the identical script from its checked-out portable core; do not assume the Hermes profile path exists.

From the source repository:

```bash
OUTPUT_DIR="$(mktemp -d)/career-copilot-demo"
python3 skills/career-copilot/scripts/run_synthetic_demo.py --output-dir "$OUTPUT_DIR"
```

Generated artifacts:

- `demo-result.json`
- `tracker.csv`
- `tracker-review.json`
- `interview-brief.md`
- `offer-negotiation.md`
- `gmail-triage.json`
- `kanban-projection.json`

Exercise the read-only relationship and debrief modes separately (their outputs must be outside the repository):

```bash
python3 skills/career-copilot/scripts/pipeline.py \
  --relationship-prep skills/career-copilot/examples/synthetic/relationship-meeting.json \
  --relationship-prep-md "$OUTPUT_DIR/relationship-prep.md"

python3 skills/career-copilot/scripts/pipeline.py \
  --interview-debrief skills/career-copilot/examples/synthetic/interview-debrief.json \
  --interview-debrief-md "$OUTPUT_DIR/interview-debrief.md"
```

## Pass criteria

- `evaluation.recommendation` is `High`.
- Exactly three requirements are supported by meaningful evidence overlap.
- The unrelated commercial-management requirement is not marked as supported.
- `tracker_rows` is `1`.
- `human_path.status` is `confirmed`.
- `vacancy_last_verified` equals the fixed evaluation date.
- `human_path_last_verified` equals the Human Path artifact's validated `retrieved_at`.
- `external_actions` is `0`.
- `tracker_review.read_only` is `true` and exactly one item is `follow_up_overdue`.
- `gmail_triage.status` is `proposed`; `gmail_reconciliation.status` is `dry_run` and its decision is `update_plan`.
- `kanban_projection.status` is `dry_run` and its decision is `create_board_plan`.
- The persisted tracker status remains `applied`; review does not mutate it.
- Protected attributes and their name/photo/date proxies are excluded from fit scoring.
- The interview brief contains Human Path, interviewer intelligence and the evidence guardrail.

The fixed default evaluation date is `2026-08-26`, making the test reproducible.
