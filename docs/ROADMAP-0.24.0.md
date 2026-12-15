# Career Copilot 0.24.0 — Job Radar and Codex Desktop

Spanish version: [docs/es/ROADMAP-0.24.0.md](es/ROADMAP-0.24.0.md).

- **Job Radar (#59, #60).** Get [source suggestions](../skills/career-copilot/references/onboarding-radar-sources.md) and search selected public Greenhouse and Lever boards. Review findings before adding them to the existing private tracker. Searching does not apply, contact, or write to the tracker. Scheduling requires separate opt-in and host setup.
- **Codex in ChatGPT Desktop on macOS.** [Install the local plugin](CODEX.md#install-in-chatgpt-desktop-on-macos) from the versioned release ZIP. This is not an OpenAI directory listing or a ChatGPT/Work integration.
- **Practice from a confirmed skill gap (#57, experimental).** [Preview a plan](../skills/career-copilot/references/practice-evidence.md) with an exercise, deliverable and review date. Nothing is saved or graded.
- **Confirmed search events (#58, experimental).** [Preview confirmed applications, interviews and offers](../skills/career-copilot/references/confirmed-events.md) without inferring history or calculating conversion rates.

## Upgrading and going back

Before the first approved Radar write to an existing tracker, make and verify a private backup of the whole workspace. Pause other writers while backing up or restoring. Use `workspace_backup.py` from your trusted installation with Python 3.11+ and `age`. Set `WORKSPACE` to the current private workspace, `BACKUP` to a new archive path outside it, `AGE_RECIPIENT` to your backup public key and `AGE_IDENTITY` to its private identity file. Keep both the archive and identity private and separate.

```bash
python3 "$SKILL_DIR/scripts/workspace_backup.py" create --source "$WORKSPACE" --output "$BACKUP" --recipient "$AGE_RECIPIENT"
python3 "$SKILL_DIR/scripts/workspace_backup.py" verify --archive "$BACKUP" --identity "$AGE_IDENTITY"
```

Preview does not migrate the tracker. The first approved Radar write adds `radar_evidence`; `v0.23.0` cannot read that header. To return to `v0.23.0`, keep the migrated workspace intact, set `RESTORED` to a **new separate directory**, restore and point the older version at that directory:

```bash
python3 "$SKILL_DIR/scripts/workspace_backup.py" restore --archive "$BACKUP" --identity "$AGE_IDENTITY" --target "$RESTORED"
```

Review the restored tracker before using it. Changes made after the backup stay in the migrated workspace; they are not automatically copied back. Do not strip the new column or overwrite the migrated workspace to downgrade. Other marketplace pins and private installations are unchanged by this release.