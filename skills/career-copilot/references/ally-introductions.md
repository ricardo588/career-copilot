# Manual introductions through an ally (OP-10)

This optional local workflow starts with one tracked opportunity and a person the candidate already knows. The candidate names the ally and supplies the relationship and why it is relevant. [Human Path](human-path-and-interviewer-research.md) supplies dated evidence for identity and current company. The command does not discover people, check links, assume willingness, request a referral, send anything, or change application status. An ally for a different company, a plausible identity, or a radar-only lead is outside this first cut. Continue via the normal application route if there is no suitable ally.

Run from the skill directory with a verified Python 3.11+ interpreter. Use the skill directory that contains this reference (the parent of `references/`); do not assume the skill is installed under the default Hermes home. Pass your private workspace explicitly; it is not the skill directory. The input JSON and any saved state are private; keep them outside Git and the installation. Use an existing workspace with `tracker.csv`. The [fictional input](../examples/synthetic/ally-introduction.json) expects tracker ID `opp-001`, company `Acme Cloud Services`, role `Transformation Lead`, and a nonblank status.

Use `python3.11` in the examples, or replace it with the interpreter you already verified runs Python 3.11 or newer. Set `WORKSPACE` to the absolute path of the private workspace, `PRIVATE_ENTRY` to the private JSON file, and `OPPORTUNITY_ID` to the exact tracker ID.

```sh
python3.11 -B scripts/ally_introductions.py record --workspace "$WORKSPACE" --lang en < "$PRIVATE_ENTRY"
```

Despite the subcommand name `record`, the command above only previews. It does not create or change a record unless you also supply the exact approved plan identifier as shown below.

Verify the exact ally, opportunity, draft and action. If you approve **saving the local record**, repeat with the same input, exact workspace path and language, using the returned `plan_sha256` as `APPROVED_PLAN_SHA256`. This is the plan identifier, not the tracker `opportunity_id`. The token binds the reviewed input and workspace snapshot; it isn't a password or permission to send. An agent must not apply a preview without a new, exact user approval. If the host prevents the write, confirm the record is absent; do not weaken host approvals. You can review and run the documented local commands yourself.

```sh
python3.11 -B scripts/ally_introductions.py record --workspace "$WORKSPACE" --lang en --apply-sha256 "$APPROVED_PLAN_SHA256" < "$PRIVATE_ENTRY"
python3.11 -B scripts/ally_introductions.py view --workspace "$WORKSPACE" --lang en --opportunity-id "$OPPORTUNITY_ID"
```

For Spanish output and drafts, use `--lang es` in every command. Each entry has `opportunity_id`, `stage`, and `on` (`YYYY-MM-DD`, never future). In addition:

- `proposed`: `ally` (exact candidate-selected name), `relationship`, `bridge`, `human_path` (explicit `relationships` and `retrieved_at`). Select exactly one contact/advocate/connector with confirmed identity and company in the supplied artifact, a direct source link without credentials/query/fragment, and `freshness` within 90 days of `on`. The tool validates supplied evidence; it does not verify it online. The draft omits the source, relationship notes and CV.
- `authorized`: `draft` (exact saved draft). Record this only after the candidate approves that wording for that named ally; choose the channel personally before doing anything outside the workspace. Approval does not mean the request was sent or accepted. Use the date the approval was given, do not backdate stale evidence to obtain a new approval.
- `introduced`: `evidence` (short private reference to the candidate's confirmation that the ally actually put both people in contact). An offer to help, an acknowledgement, or a separately sent request does not count.
- `responded`: `evidence` (short private reference to an actual reply from the person introduced, not the ally). A reply does not establish an interview, application or referral.
- `closed`: `reason` (`candidate_declined`, `ally_declined`, `no_response`, or `took_other_route`). Close only by choice; time and silence do not move state on their own. Closing preserves history. One case per opportunity in this cut; no reopen or alternative-ally workflow.

Use a short reference you recognize, not message contents, email addresses, access links or a CV. `ally-introductions.json` is a private activity history, not a second vacancy tracker. An unapplied preview does not create it. A mismatched approval, changed tracker, or disallowed transition fails without writing a new event. The applied file is read back, and replaying the same current event after a new preview is a no-op. `view` is read-only and can be scoped to one opportunity. No message-sending, calendar, browser, integration or external operation is part of this route.
