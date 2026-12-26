# Install with Hermes Agent

Versión en español: [docs/es/HERMES.md](es/HERMES.md).

This is the Hermes-specific adapter. For Claude Code or OpenClaw, use the [installation overview](INSTALL.md) and their host guide instead; host commands are not interchangeable.

## What this route installs

This route installs the complete, isolated Career Copilot profile: profile configuration, documentation and the canonical `career-copilot` skill. It is not a Hermes Marketplace/catalog install. The profile-install lifecycle has been verified locally with Hermes Agent 0.20.0+; catalog admission is a separate human-review process.

Installation does not create a candidate workspace, configure a provider, or take an external action.

## Requirements

- [Hermes Agent](https://hermes-agent.nousresearch.com/docs/installation) 0.20.0 or newer
- Python 3.11 or newer
- Git
- A Hermes model provider configured by the user before chatting
- A private candidate-workspace location outside the checkout and Hermes profile directory

Verify the local tools:

```bash
hermes --version
git --version

if python3 -c 'import sys; raise SystemExit(sys.version_info < (3, 11))' 2>/dev/null; then
  CC_PYTHON=python3
elif python3.11 -c 'import sys; raise SystemExit(sys.version_info < (3, 11))' 2>/dev/null; then
  CC_PYTHON=python3.11
else
  unset CC_PYTHON
fi

if [ -n "${CC_PYTHON:-}" ]; then
  "$CC_PYTHON" --version
fi
```

Continue only if the last command prints Python 3.11 or newer. If it does not, install a supported Python, or set `CC_PYTHON` to the command for a supported interpreter you already have and check its version. `python3` may still point to an older system Python. For Career Copilot commands in this and other guides, use the interpreter you verified; you do not need to change your `PATH`.

## Install a pinned release

Open the [latest stable release](https://github.com/ricardo588/career-copilot/releases/latest) and set `CC_TAG` in your terminal to the exact tag shown there. Use this route for a new profile, not to overwrite an existing one.

```bash
: "${CC_TAG:?Set CC_TAG to the reviewed release tag}"
git clone --depth 1 --branch "$CC_TAG" \
  https://github.com/ricardo588/career-copilot.git "$HOME/src/career-copilot"

hermes profile install "$HOME/src/career-copilot" \
  --name my-career-copilot --alias

hermes -p my-career-copilot config migrate
hermes -p my-career-copilot skills list
```

Confirm that `career-copilot` is available before starting a chat. If you want the official catalog package instead of the isolated profile, see [its pinned version and requirements](PLUGIN_MARKETPLACE.md).

For the chat step, run `hermes -p my-career-copilot setup` and configure the model provider you intend to use in this profile. The local workspace and its checklist can run without a model provider. A remote model may process what you share in chat; this is separate from optional Gmail, Obsidian and Sheets access.

## Create a private workspace and start onboarding

Choose a location that is not the clone, not the installed profile, and not any Git repository:

```bash
SKILL_DIR="$HOME/.hermes/profiles/my-career-copilot/skills/career-copilot"
WORKSPACE="$HOME/Documents/CareerCopilot"
"$CC_PYTHON" "$SKILL_DIR/scripts/bootstrap_workspace.py" --workspace "$WORKSPACE"
```

For a new Markdown or text CV, follow the [short first-CV route](FIRST-CV.md) before `start`: preview, stage a pending fact and confirm it separately. For manual onboarding or the full PDF/DOCX route, run `"$CC_PYTHON" "$SKILL_DIR/scripts/onboarding.py" --workspace "$WORKSPACE" start` instead.

Once you have configured your model provider for this profile, open the chat:

```bash
hermes -p my-career-copilot chat -s career-copilot
```

To start the conversation, use the [onboarding prompt in the user guide](USER-GUIDE.md#5-review-or-create-your-base-cv) and add the exact path you chose for `WORKSPACE`. A shell variable is not automatically shared with the chat.

`draft_only` blocks external actions. A user may explicitly choose `confirm_each_external`, but every exact action and destination still needs fresh confirmation. For a profile that must never change modes, initialize with `start --lock-draft-only`.

### Resume and check your next step

In a new terminal, repeat the interpreter check and set `SKILL_DIR` and `WORKSPACE` to the same locations. Run `"$CC_PYTHON" "$SKILL_DIR/scripts/onboarding.py" --workspace "$WORKSPACE" status` to inspect the saved checkpoint and any pending CV proposal; do not use `--reset` to resume. Then reopen the chat and refer to the same workspace.

To check progress without writing anything, run:

```bash
"$CC_PYTHON" -B "$SKILL_DIR/scripts/onboarding.py" --workspace "$WORKSPACE" readiness --lang en
```

To report your base CV as reviewed, add `--confirm-reviewed-cv` only after you have reviewed the current registered file. This confirmation applies to that check only. After you [review and save your first STAR story](USER-GUIDE.md#73-prepare-your-first-star-story), look for one reusable story and read `next_step` to see what to do next. Merely drafting or confirming the story in chat does not save it in the bank.

## Update and remove safely

If you installed from a local clone as shown above, `hermes profile update` reads that **same directory**; it does not fetch the next release. Before updating, [create and verify a workspace backup](../skills/career-copilot/references/encrypted-backups.md), and store its recovery key separately. Back up any CV stored outside the workspace separately, too; a reference is not a copy.

**1. Test the reviewed release separately.** Confirm that `CC_TAG` is the new tag you reviewed on GitHub.

```bash
: "${CC_TAG:?Set CC_TAG to the reviewed release tag}"
git clone --depth 1 --branch "$CC_TAG" \
  https://github.com/ricardo588/career-copilot.git "$HOME/src/career-copilot-test"
hermes profile install "$HOME/src/career-copilot-test" \
  --name career-copilot-upgrade-test
hermes -p career-copilot-upgrade-test skills list
```

Verify that `career-copilot` is enabled. Use a separate workspace and fictional data to test it; don't point the test profile at your real workspace.

**2. Update the original profile.** Use these steps only if `hermes profile info my-career-copilot` shows that it was installed from the local clone below. Record the installed tag and set `CC_PREVIOUS_TAG` to that exact value before switching the clone. Run `git -C "$HOME/src/career-copilot" status --short` first. If there are local changes, stop before switching tags.

```bash
git -C "$HOME/src/career-copilot" fetch --depth 1 origin tag "$CC_TAG"
git -C "$HOME/src/career-copilot" switch --detach "$CC_TAG"
hermes profile update my-career-copilot
hermes profile info my-career-copilot
hermes -p my-career-copilot skills list
```

Confirm only if the prompt shows the expected profile and source. Do not use `--force-config`. Verify the version, then resume with the same workspace. If you cancel at the prompt, your installed profile stays unchanged, but the clone still points to the new tag. If you are interrupted after confirming, check the installed version and skill before resuming; an automatic rollback is not guaranteed. To reinstall the previous software in this example, run `git -C "$HOME/src/career-copilot" switch --detach "$CC_PREVIOUS_TAG"` and repeat the last three commands above. This rolls back the installed package, not your data.

**3. Restore data only if needed.** First restore to a new folder and check the result. A restored checkpoint can still point to the original paths of documents such as your CV. To resume at the original path after data loss, restore there only if it is new or empty; keep any existing folder as a separate copy. Never overwrite or delete your only copy. See the backup guide for restore commands.

**If an interrupted update reports `has no recorded source`:** stop using the profile until you verify both the installed skill and the recorded source. In Hermes 1.0.2, the skill can remain intact even when that source record is missing. Save the profile's `config.yaml` to a separate private location first; the workspace backup does not include it. If the file is missing or unreadable, use a known-good private copy or stop before reinstalling. Check the local clone is on the reviewed tag you intend to use. Only then preview `hermes profile install "$HOME/src/career-copilot" --name my-career-copilot --force` and confirm the exact path and profile. **This can reset `config.yaml`; it is not a normal update.** Restore the saved configuration locally and verify it, `hermes profile info my-career-copilot`, the installed skill, and the unchanged workspace before resuming. Do not delete the profile or share its configuration in chat.

To remove the test profile, run `hermes profile delete career-copilot-upgrade-test` and type its exact name when prompted. This deletes that Hermes profile, not the separately stored private workspace. Do not delete your working profile to update it.

## Verify isolation

- Candidate state exists only under the chosen private workspace.
- A source CV stays at its user-chosen local path and is never copied into the checkout or profile.
- No CV, contacts, compensation data or credentials appear in the checkout.
- External integrations remain disabled until the user configures and authorizes them.

See [host evidence](AGENT-HOSTS.md), [privacy](PRIVACY.md) and [troubleshooting](TROUBLESHOOTING.md).