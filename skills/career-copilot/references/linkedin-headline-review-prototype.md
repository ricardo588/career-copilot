# LinkedIn headline review — local prototype (OP-03)

This prototype reviews only the headline. It does not read a LinkedIn profile, CV, story bank or tracker. It does not use a model, network, account or saved state. Run it yourself in a private terminal: it reads one JSON object from standard input and displays the report without saving it. Do not paste a private profile into chat or add a filled input file to Git. Only add wording you want the program to consider; the labels do not sanitize sensitive text incorrectly marked as public. Avoid redirects to shared locations and consider whether your terminal retains scrollback.

From the skill directory in the prototype checkout, try the fictional examples:

```sh
python3 -B scripts/linkedin_headline_review.py --lang es < examples/synthetic/linkedin-headline.es.json
python3 -B scripts/linkedin_headline_review.py --lang en < examples/synthetic/linkedin-headline.en.json
```

The Spanish example returns a draft using two confirmed phrases and flags the unsupported title and the private segment without printing them. The English example recommends retaining the current headline because it matches the selected wording in the same order. These scenarios test the behavior, not whether a person finds the wording persuasive.

## Prepare your own input

Copy the shape of either example into a new UTF-8 JSON file **outside Git**. Replace the fictional fields. Run the same command with input redirected from that private file.

- `schema_version`: `1`. `target_role`: the goal you confirmed, not a title the tool can put in the draft; you decide which phrases fit that goal. `current_headline`: your pasted text, or an empty string. For now the tool compares whole segments separated by the ASCII `|` character, ignoring only surrounding segment whitespace. Other structures remain one segment, not a semantic comparison.
- `evidence`: up to 12 records. Each has an `id` (`E1` to `E99`), `phrase` (the exact wording, up to 100 characters, no `|`), `source` (`reviewed_cv`, `approved_story`, or `user_confirmed`) and `status` (`confirmed_public`, `private`, or `unverified`). Mark `confirmed_public` only after you have checked both the fact and the exact wording you are comfortable sharing. A source label is a reference you supplied, not independent verification. Do not paste raw notes or employer-confidential text.
- `selected`: up to three evidence IDs you chose for the target role, in the intended order. If you choose none or any selected phrase is private or unverified, no draft is returned. If the joined wording exceeds the prototype's own 180-character budget, it requests shorter wording rather than truncating. This budget is not a statement about LinkedIn's current limits.

## Interpret the result

`current_review` flags each segment by its position without echoing the current headline. `supported` means exact match to a phrase you marked `confirmed_public`; `not_public`, `unverified`, or `no_exact_support` means do not copy that segment forward without rechecking. An unmatched phrase is not necessarily false. `support` identifies the evidence ID and source type for each selected public phrase used. There are four outcomes:

- `draft`: a candidate headline assembled verbatim from the selected, approved phrases. Review the combined meaning before copying anything.
- `keep_current`: the existing wording and order already match the selected public phrases. Verify that it still serves your goal; this is not a ranking or a fit score.
- `needs_public_selection`: there is no sufficiently approved selection.
- `draft_too_long`: shorten approved wording or reduce the selection yourself.

Malformed input exits with status `2` and prints a generic diagnostic without the submitted text. The prototype does not infer claims, choose relevance, verify facts, rewrite a full profile, audit what is currently visible on LinkedIn, or change your account. You can decline the draft or copy it yourself after review. “About” and “Experience” are intentionally out of scope.
