# Review a LinkedIn profile section locally

Use Career Copilot to compare your current wording with text you have checked and approved for sharing. This manual terminal option is separate from the LinkedIn contact import and from onboarding. It is available in `v0.23.0` or newer. It does not sign in, inspect a URL, use a model, open your CV or story bank, post to LinkedIn, modify the clipboard, save a draft, or read a workspace. Terminal scrollback may retain what you type and see: use a private terminal and keep confidential details out.

## Pick one section

From the skill directory of a checkout that includes `scripts/linkedin_profile_review.py`:

```sh
python3 -B scripts/linkedin_profile_review.py --section headline --lang en
python3 -B scripts/linkedin_profile_review.py --section about --lang en
python3 -B scripts/linkedin_profile_review.py --section experience --lang en
```

Use `--lang es` for Spanish prompts. Each run handles only the named section and starts fresh. No input file or JSON is needed.

1. **Set the context.** Enter your target role, which helps you pick relevant wording but does not become a job title in the draft. For Experience, identify one historical role and organization. The tool does not repeat that reference or use it to change an employer, title or date. Enter the current headline separated by `|`, or enter one paragraph or bullet per line for About or Experience, followed by a blank line. You can leave the current section blank. For Experience, a leading `- ` in the current text is treated only as a list marker.
2. **Add exact public wording.** Choose where you verified it: reviewed CV, approved story, or personal confirmation. Confirm the fact and that you can share that wording before entering it. For Experience, also confirm that it belongs to that same historical role; enter only the bullet text, without a marker. If a fact is uncertain, private, or from another position, skip it. The tool does not ask for that wording. Its source labels record what you declare; they are not independent proof.
3. **Compare and select.** The tool checks whole segments, paragraphs or bullets against the supplied wording. It reports matches by position without repeating the current text. No exact match is not evidence that a statement is false. Pick approved fragments by number, in your chosen order. If the wording and order already match, you can keep the section unchanged. Otherwise it shows a preview assembled verbatim, plus an evidence ID and source type for each part. It never treats the target role as evidence or adds a qualification on its own. With no selection, there is no draft.
4. **Decide only for this section.** Check the meaning of the combined text yourself. Type `ACCEPT` (`ACEPTO` in Spanish) to display the exact preview as text you can copy yourself, or press Enter to discard. Neither action publishes or persists anything. You can use `/quit` or `/salir` at any prompt. Run the tool again to review another section or a different historical role; no confirmation carries over.

Limits are local to this tool: up to six evidence-entry attempts, up to 12 current items, and at most three selected headline fragments, four About paragraphs, or five Experience bullets. The headline draft has a 180-character budget; the tool asks for a shorter selection instead of truncating. These are not platform limits. Exact matching checks only the text you supplied, not relevance, accuracy, privacy of wording marked public, profile performance or how the material sounds to a reader.

For maintainer checks using fictional JSON fixtures, see the [original headline prototype](linkedin-headline-review-prototype.md). The guided command is the user-facing route.
