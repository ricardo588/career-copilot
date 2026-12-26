# Start with one fact from your CV

[Español](es/FIRST-CV.md) · [User guide](USER-GUIDE.md#5-review-or-create-your-base-cv)

Use this local terminal route with a first Markdown or UTF-8 plain-text CV. It saves one reviewed fact, not a complete CV or story. For PDF, DOCX, or a workspace where you already started onboarding, use the [full CV walkthrough](../skills/career-copilot/references/cv-first-onboarding.md#terminal-walkthrough).

Open the installed `skills/career-copilot` directory. Set `WORKSPACE` to the existing private directory you created outside the installation and Git, and `CV` to the exact absolute path you have chosen to read. Use `python3.11` or another interpreter you checked is Python 3.11 or later. **Don't run `start` first.** The excerpts below go to your terminal. If you subsequently paste them into an assistant, its model provider or host logs may receive them.

1. **Preview.** The command shows numbered excerpts; it does not write a checkpoint. If all you wanted was to read, stop here.

   ```sh
   python3.11 -B scripts/onboarding.py --workspace "$WORKSPACE" cv-first-preview --cv "$CV"
   ```

2. **Stage one literal fact.** Choose one complete line. Set `LINE` to its number and `SOURCE_SHA256` to the `source_sha256` in this preview. Run this only after you decide to save that line for review. Do not paste CV text in shell arguments. Check that the resulting `cv_import.status` is `pending_confirmation`.

   ```sh
   python3.11 -B scripts/onboarding.py --workspace "$WORKSPACE" cv-first-stage --cv "$CV" --line "$LINE" --source-sha256 "$SOURCE_SHA256"
   ```

3. **Resume and confirm separately.** Read the pending fact and the current `cv_import.review_id` using `status`, even in a new terminal with the same `WORKSPACE`. If the text is correct and you want to apply it, set `REVIEW_ID` to the ID just returned and run the second line. If you don't want to apply it, stop after `status`.

   ```sh
   python3.11 -B scripts/onboarding.py --workspace "$WORKSPACE" status
   python3.11 -B scripts/onboarding.py --workspace "$WORKSPACE" cv-confirm --expect-review-id "$REVIEW_ID"
   ```

Read `cv_import.status` after confirmation: `confirmed` means the fact was applied; the source CV remains unchanged. Follow the next question in the result. If the source changes before staging, repeat the preview. If a checkpoint already exists, inspect it with `status`; don't reset to force this route. If confirmation refuses a stale ID or changed source, stop and check the pending state instead of substituting a different fact. Continue to the [first STAR story](USER-GUIDE.md#73-prepare-your-first-star-story) separately. This route is verified in the terminal, not as autonomous chat through a first saved STAR.
