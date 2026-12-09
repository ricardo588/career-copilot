# Checkpointed private onboarding

## Goal

Create a candidate-owned workspace without storing personal information in the distributable skill. Onboarding is resumable, phase-based and complete only after required evidence, eligibility and permission fields are present.

## Initialize

Use the private workspace path explicitly supplied in the current request or confirmed with the user. The portable package has no injected workspace setting: installation or enablement never chooses or creates one. It must be outside the installed profile/distribution and outside any Git clone containing Career Copilot.

```bash
python3 scripts/bootstrap_workspace.py --workspace <WORKSPACE>
python3 scripts/onboarding.py --workspace <WORKSPACE> start
```

`start` resumes an existing checkpoint. Use `--reset` only when the user explicitly wants to discard the onboarding checkpoint; it does not delete profile, rules or tracker files.

## Conversation phases

Ask one phase at a time and allow the user to skip optional fields. The first question is always whether the candidate already has a CV.

1. **CV availability** — ask `documents.has_cv`.
2. **CV extraction and confirmation** — when true, request a local CV, follow `cv-first-onboarding.md`, and ask the user to confirm or correct the proposal. Never apply extracted fields silently.
3. **Goals and evidence** — ask only for required items the CV did not establish or the user rejected.
4. **Constraints** — at least one user-confirmed eligible country or location; optional work modes, employment types, structured `job_eligibility`, accommodations and exclusions. These are candidate declarations, not demographic inferences or fit evidence.
5. **Preferences** — industries, source priority and vacancy freshness.
6. **Search strategy** — ask for optional target-company names and then run [Radar source discovery](onboarding-radar-sources.md) using declared roles, geography and preferences. With permission and a public-search tool, find candidate career sources, verify supported ATS feeds and keep general portals as manual sources. Without the tool or permission, rely on dated [catalog coverage](portal-catalog.md) and supplied links. The candidate can skip discovery or choose which entries go into private `radar-sources.json`; no timer starts. Legacy target-company names and selected portal IDs remain supported in the separate private rules file and do not by themselves activate Radar adapters.
7. **Career direction** — optional success criteria, values, non-negotiables, tolerable tradeoffs, development gaps and a candidate-approved departure narrative. Keep facts, interpretations and preferences separate; blank stays unknown and does not filter roles.
8. **Compensation** — optional and disabled unless the user wants it considered.
9. **Permissions** — tracker update policy and external-action mode. `draft_only` is the default; `confirm_each_external` requires explicit opt-in.
10. **Integrations** — optional and disabled by default.

List the machine-readable catalog with:

```bash
python3 scripts/onboarding.py --workspace <WORKSPACE> questions
```

## Checkpoint each answer

Use JSON values to preserve arrays, booleans and numbers:

```bash
python3 scripts/onboarding.py \
  --workspace <WORKSPACE> answer \
  --field profile.target_roles \
  --json-value '["Program Director","Transformation Director"]'
```

For a string, either use `--value '<text>'` or valid JSON with `--json-value`. Do not put secrets on the command line.

After each phase:

```bash
python3 scripts/onboarding.py --workspace <WORKSPACE> status
```

Report progress and the next phase without echoing private answers unless requested.

If the candidate has no CV to import, offer the [editable blank template](cv-first-onboarding.md#start-with-a-blank-base-cv). It can be used independently, before configuring a workspace or sharing any private information.

## Read-only readiness checklist

From the installed skill directory, run:

```bash
python3 -B scripts/onboarding.py --workspace "$WORKSPACE" readiness --lang en
```

Use `--lang es` for Spanish. `python3 -B scripts/readiness.py --lang en` can also run before a workspace is selected. Unlike `status`, the checklist does not initialize missing directories or migrate old checkpoints. It prints JSON to stdout; no report is saved. Each item says **Ready**, **Missing**, **Unverified**, or **Not applicable** and gives a short reason. The report recommends one next step; `--goal vacancy` and `--goal interview` keep the direct route available without requiring a complete setup or a story bank.

- **CV and stories:** the command checks a registered CV's local file metadata without opening the CV. Imported fields or a file's presence do not establish that the CV was reviewed. Use `--confirm-reviewed-cv` only after the candidate confirms the current file for this run; it writes nothing. A CV outside the workspace is left unverified. If the next step is the CV and the file is not known to be available, `next_step.template` points to the blank Markdown file for the selected language, relative to the skill directory. The command does not copy it or register a file. The story bank is read locally to produce counts only; drafts, unconfirmed entries and restricted stories are not counted as reusable.
- **Workspace and integrations:** local destinations are `notes/` and `applications/` under the explicit workspace. Only the local CSV header is checked, not its rows. For selected integrations, the checklist reports local configuration, not working access. For a configured Obsidian destination it identifies the configuration key, not the private path value. It does not open vaults, read environment-supplied credentials or call external services. A hand-written YAML profile may require the same optional PyYAML reader as the main pipeline; if unavailable or the file is unsafe or invalid, those checks stay unverified. Onboarding's JSON-compatible YAML needs no extra dependency.
- **Host evidence:** the command does not inspect profiles, registries or runtime state in other hosts. Use `--host` and `--skill-installed`, `--skill-enabled`, `--skill-available` (or matching `--plugin-*` flags) only for explicitly observed evidence. Values are `yes` or `no`; omission means unknown. `--skill-version` and `--plugin-version` accept an observed numeric version. If a route genuinely needs no plugin, mark it with `--plugin-not-applicable` instead of reporting a missing dependency.

## Required completion fields

- `documents.has_cv`
- when `documents.has_cv` is true: `documents.primary_cv` and either confirmed CV proposals or an explicit manual fallback
- `profile.target_roles`
- `profile.target_seniority`
- `profile.strengths`
- `profile.verified_evidence`
- at least one of `constraints.countries` or `constraints.locations`
- `permissions.tracker_updates`


Blank means unknown, never permission to infer.

## CV-first commands

When a CV exists, use `read_file` locally, stage supported fields with `cv-propose`, present the proposal to the user, and call `cv-confirm` only after the user confirms or corrects it. If extraction cannot be completed locally, use `cv-skip` and continue manually.

```bash
python3 scripts/onboarding.py --workspace <WORKSPACE> \
  cv-propose --json-file <PRIVATE_PROPOSAL_JSON>

python3 scripts/onboarding.py --workspace <WORKSPACE> \
  cv-confirm --overrides-json '{}' --reject-fields-json '[]'
```

See `cv-first-onboarding.md` for the proposal schema, inference rules, privacy requirements and scanned-document fallback.

## Locked draft-only profiles

Initialize a user/profile that must never perform external actions with:

```bash
python3 scripts/onboarding.py \
  --workspace <WORKSPACE> start --lock-draft-only
```

The lock persists through `start --reset`. The onboarding `answer` command cannot modify the lock or select `confirm_each_external` while locked. Removing the lock requires an intentional manual policy migration outside conversational onboarding.

## Finalize

When `missing` is empty:

```bash
python3 scripts/onboarding.py --workspace <WORKSPACE> finalize
```

Finalization:

- validates required fields;
- writes JSON-compatible YAML to `profile.yaml` and `rules.yaml`;
- preserves existing `profile.verified_evidence` and, when the private bank is empty, migrates references into stable records in `stories.jsonl` without inventing metrics;
- creates one-time `.pre-onboarding.bak` copies of existing files;
- updates the private checkpoint to `complete`;
- never modifies `tracker.csv`.

## Edge cases

- **Interrupted conversation:** call `start` or `status`; do not restart questions already answered.
- **Candidate changes direction:** update only the changed fields, then finalize again.
- **Sensitive value accidentally offered:** do not persist secrets; ask the user to rotate them if exposed.
- **Conflicting answers:** label the conflict and ask before replacing the stored value.
- **Multiple candidates:** use separate workspaces and, when supported by the host, separate host profiles or projects.
- **Incomplete evidence:** preserve the gap; do not create achievements or metrics.
- **Current location in CV:** treat it only as a proposed eligible location and require confirmation.
- **Scanned or unreadable CV:** use local OCR if available; otherwise switch to explicit manual fallback. Never upload it to an external parser by default.
- **Workspace inside profile/repo:** stop and select an external private directory.
