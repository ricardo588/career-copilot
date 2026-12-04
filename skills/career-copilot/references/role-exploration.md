# Explore roles and resume an initial plan

This optional local workflow is for someone who has not picked a target role. An existing job posting or interview takes its normal direct path through the checklist (`--goal vacancy` or `--goal interview`). Never require an exploration plan first, complete onboarding on the user's behalf, change target roles, or start an external search.

## Route before any generation

For exploration or plan-only resume, hand off to the human-operated local terminal commands below. Do not simulate their output, operate the interactive prompts as the user, add an automated confirmation, or send private evidence or the saved plan into chat. Let the person select an existing private workspace; don't discover or initialize it for them. If the user only wants to resume, provide the resume command directly: it needs neither the CV nor a model.

## Explore after reviewing the base CV

From the installed skill directory, the person runs this on a Mac with the on-device Apple Foundation Model available via `fm`. Nothing installs or starts a service. Add `--confirm-reviewed-cv` only if they reviewed the current registered CV. Without this attestation the local gate stops; it does not require complete onboarding, a confirmed story bank, or connected accounts.

```sh
python3 -B scripts/role_flow.py --workspace '<private-workspace>' --lang en --mode explore --confirm-reviewed-cv
```

For Spanish use `--lang es`. The program locally reads the registered CV and asks the person for two excerpts they approve for local analysis. Paste one excerpt at a time at the prompts, not in the shell command or a shared chat. Keep contact or confidential details out; each excerpt must match within an extracted line (whitespace normalized) and be between 8 and 240 characters. No full CV or excerpts are passed to a cloud model. Where PDF text extraction is unavailable or the CV is an image, use a reviewed text CV or compare manually. If this on-device runtime is unavailable, compare manually; there is no automatic fallback provider.

The on-device model receives only those approved excerpts and proposes pairs of role IDs and evidence IDs from a small catalog. Code rejects missing, duplicate or unknown references and unexpected fields. It displays only the validated excerpts, role hypotheses, and predefined questions and follow-up steps; the model cannot generate a factual statement or write anything. A literal citation does not prove whether the suggested role is a good interpretation, and it is not an eligibility or market assessment. If the model cannot propose two usable routes from the catalog, no comparison is presented and nothing is stored.

## Select, confirm, and resume

Choose A, B, both, or neither. The local program renders the exact selected steps and destination before asking for separate approval. In English type `SAVE` only if those exact steps should be saved; in Spanish type `GUARDAR`. Selecting, closing the prompt, or replying with a generic yes is not approval. The program writes only those steps, their initial pending status, and a UTC creation timestamp. It checks that the workspace directory has not changed, never replaces an existing plan, and reads it back before reporting success. No profile, CV, tracker, evidence excerpt, or transcript is written by this flow.

To resume from another terminal session, select the same private workspace explicitly. This command displays the stored steps and date without asking to save them again or reading the CV:

```sh
python3 -B scripts/role_flow.py --workspace '<private-workspace>' --lang en --mode resume
```

The plan is a local owner-only file, not encrypted; folder sync or backups remain under the user's control. Do not run these commands in a shared terminal or log their private output. Editing, marking complete, replacing or deleting a plan from the workflow are not included. `initial_plan.py` is a lower-level command for trusted local callers; it is not a substitute for the human confirmation step, and the chat agent must not invoke `save --confirm` for this workflow.
