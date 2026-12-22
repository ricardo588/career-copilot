# Offer records and negotiation drafts

## Intent

Keep private offer records source-dated and read-only by default. Compare the total package instead of reducing the decision to base salary alone. Draft negotiation language locally and never send, accept, decline, sign or reject without exact authorization and a verified readback.

## Private record shape

Store candidate-owned offer records in the private workspace only. Preserve the source record and label each key field as confirmed or unknown:

- `source`
- `date_received`
- `currency`
- `geography`
- `employment_type`

The record may also include a package comparison for:

- `base`
- `variable`
- `equity`
- `benefits`
- `location`
- `flexibility`
- `scope`
- `risk`
- `candidate_tradeoffs`

Each category should keep the offer value separate from the candidate priority or tradeoff note.

## Read-only offer decision card

From the skill directory, preview the same UTF-8 negotiation JSON (up to 256 KiB). The example is fictional; `es` translates the labels, not the text in the offer:

```sh
python3.11 scripts/pipeline.py --offer-negotiation examples/synthetic/offer-decision.json --offer-decision en
```

In the user's private copy, `record` keeps the source and date alongside currency, geography and employment type. Under `package`, the card reads `scope`, `manager`, `team`, `learning`, `trajectory`, `work_mode`, `location`, `flexibility`, `conditions`, `base`, `variable`, `equity`, `benefits` and `risk`. Each can be absent. Use `"offer": {"value": "two office days per week", "status": "confirmed"}` only after the person checks the term. If not confirmed, use `"status": "unknown"` inside `offer` or leave it out. An unlabelled value does not become a fact. Keep amounts with their currency, gross/net basis and period as text; the card does not calculate a total or value equity. A flat `value` with explicit sibling `status` is also accepted for a package entry.

Add `candidate_priority` inside an entry to show what matters to the person next to the term. Use the optional top-level lists `candidate_priorities`, `decision_tradeoffs` and `questions` for overall preferences, explicit concessions and questions to verify. For example: “I could trade one remote day for a predictable travel schedule” is a trade-off, not an offer term. The previous `candidate_tradeoffs.offer`, package notes, market notes, negotiation drafts, and authorization metadata are not included in the card. `requested_action` must be absent or empty. Use the existing negotiation brief separately for local drafts, not for executing actions.

Unknown terms stay visible. If a material term is missing, add a specific question to `questions`, verify it independently, update the private source yourself and rerun the same command. The command reads only the selected record and prints to the terminal; it does not save, fetch source links, consult a model, update the tracker, or send, accept, decline or sign anything.

## Market research

Any market note must carry its own source URL and date.

- Do not state a market fact without a source.
- Do not reuse a stale market note without its retrieval date.
- Keep market research in the private workspace; do not embed uncited claims in drafts.

## Draft kinds

Offer negotiation drafts are local only and may be one of:

- `acknowledgement`
- `clarification`
- `counterproposal`
- `accept`
- `decline`

These are draft labels, not permission to execute an external action.

## Authorization boundary

Never treat the following as complete unless exact authorization and verified readback exist for the specific destination and action:

- accept
- decline
- reject
- sign
- send

If the requested action is not exact and read back, keep the output as a draft and stop there.

## Advice boundary

Offer negotiation support is not legal, tax or financial advice.

## Synthetic example

- `skills/career-copilot/examples/synthetic/offer-negotiation.json`
