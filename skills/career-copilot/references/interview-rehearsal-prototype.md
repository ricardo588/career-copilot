# Interview rehearsal — local prototype (OP-04)

One behavioral question, one follow-up and one retry. This is an experimental self-review loop; it has automated coverage with fictional examples, not a human usability evaluation. It is not a native agent integration. It complements interview intake, assessment prep and post-interview debrief; it does not replace them. Run it yourself in a private terminal; it is for practice before an interview, not for use during a real assessment.

From the repository root of a checkout that includes the tool (not available in `v0.22.0`):

```sh
python3 -B skills/career-copilot/scripts/interview_rehearsal.py --lang es
python3 -B skills/career-copilot/scripts/interview_rehearsal.py --lang en
```

1. Answer the question in one line. Then mark an excerpt for each of three lenses: relevance to the question, what you personally did, and how you checked the result. Select a displayed fragment with `#1`, `#2`, etc., or paste a more precise verbatim excerpt (up to 240 characters). Numbered fragments come from punctuation, not an assessment of relevance. Numbers restart for each attempt. An unavailable number or a quote that does not match repeats only that selection; Enter skips it without losing your answer or earlier selections. You can type `/salir` or `/quit` at any prompt.
2. The program shows the marked excerpts, asks one follow-up for the first unmarked lens, and takes your second full attempt. If all lenses are marked, it asks what record or observation supports the result and what it does not establish. It never asks you to make an outcome sound bigger or invent a number.
3. Mark your excerpts again. The final comparison shows what you marked in each answer and whether the excerpt was added, removed, changed, unchanged or missing in both. A different or added excerpt is **not** automatically an improvement. An exact quote proves only that you said it, not that it belongs to that lens or that the claim is true.

The prototype does not use a model, network, workspace, CV, tracker or integrations, and it does not save the answers. Terminal scrollback can retain what you type and any fragments the tool displays; omit confidential details. No employability score. Scripted validation checks that numbers reduce input and mistakes are recoverable; it does not establish how natural the flow feels to a person. For example, if you mark “It went well,” the quote is accepted as something you said, not as evidence that it went well. If all lenses are marked, the follow-up still asks what supports that claim and what the source does not prove.
