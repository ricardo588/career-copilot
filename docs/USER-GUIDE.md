# Career Copilot — Step-by-step user guide

[Versión en español](es/USER-GUIDE.md) · [Choose your next step](WORKFLOWS.md) · [Request a feature](#request-a-feature)

A job catches your eye. You remember a project that fits, but your CV doesn't tell that story, and you can't quite recall the details you'd want for an interview. Career Copilot helps you put what you did into words you can stand behind. It doesn't decide for you or promise interviews or offers.

**Your first result:** a reviewed base CV, one story from your own experience, and a next step for your search. You don't need Gmail, Obsidian, or Google Sheets. If you already have a job posting or an interview, use the [shortcut](#shortcut-i-already-have-a-job-posting-or-an-interview) once your base CV is ready.

## 1. Know what Career Copilot can do for you

Use it to organize your experience, compare jobs with your criteria, and prepare interview answers or other drafts you can review. It distinguishes what you've confirmed from an inference or an open question. You decide what to do with the result. It doesn't apply for jobs, publish your material, or contact anyone on your behalf.

## 2. Choose your host

The host is the assistant you use to run Career Copilot. Open the [installation selector](INSTALL.md) and choose **one** route. If you want a dedicated profile and don't already have a host, start with Hermes Agent. If you already use Claude Code, OpenClaw, or Codex, follow its own guide. The [host support reference](AGENT-HOSTS.md) distinguishes verified installation from feature parity. ChatGPT is guidance-only: it does not install the skill or access your local workspace.

## 3. Install and check that it loaded

Follow your host's guide. Check that the host recognizes `career-copilot` before sharing personal information. If it doesn't appear, check that you're in the intended session or profile and follow the [troubleshooting guide](TROUBLESHOOTING.md) or your host's own verification steps. Once it appears, return here. Don't mix commands across hosts.

## 4. Set up your private workspace

This is your search folder, not the repository or the folder where your host installed the skill. Choose a path outside Git and outside the host package, profile, or cache. Use the documented setup for your host and confirm the path before adding anything private. See [privacy and storage](PRIVACY.md) for how the workspace is separated from the software.

- **Keep private:** your CV and evidence, goals, stories, tracker, correspondence, contacts, pay details, interview notes, and backups. The original CV may stay at the private local path you choose. Never put passwords, tokens, OAuth codes, or account credentials into a chat or repository.
- **Share deliberately:** a version of your CV that *you* send to a named recruiter is shared with that recipient, not public. A public job posting can be a source; your application status, notes, and assessment of fit are private.
- **Keep public materials separate:** product code, empty templates, synthetic examples, and official release notes can belong in the project. Never use your own workspace files, screenshots, or candidate records in an issue or public example.

## 5. Review or create your base CV

A reviewed base CV gives Career Copilot the context it needs for personal recommendations. If you don't have one or prefer not to share your existing CV, **make a new one using only the facts you're willing to provide**. A text draft is enough; it doesn't have to be a PDF. If you prefer not to share that context either, stop before personalized advice rather than asking the assistant to guess.

**Before giving access to a file:** even if a document is stored and read on your device, the configured model provider may process the extracted text unless you're using a verified local model. Don't share details you don't want processed. A home address, identity numbers, private third-party details, and confidential employer information are not needed to establish your professional experience.

Once you have a private workspace and have opened a Career Copilot session, paste:

> Help me start or resume Career Copilot onboarding. Ask one short question at a time. First ask whether I have a CV and want to use it. Before reading a file, explain where its text may be processed. If I don't have a CV or don't want to use my old one, help me draft a new base CV from facts I choose to share. Keep confirmed facts separate from suggestions and leave unknowns open. Ask me to review the CV before evaluating jobs. Keep `draft_only` and leave integrations off.

This prompt is a conversation starter, not an installation command. Use your host's setup or the [Hermes guide](HERMES.md) to start or resume its stored onboarding state. For a route without chat, follow the [terminal CV walkthrough](../skills/career-copilot/references/cv-first-onboarding.md#terminal-walkthrough). Use `python3.11` or substitute your verified Python 3.11+ interpreter in the commands below.

> Run the Career Copilot readiness checklist on my private workspace, without changing anything. Show what is ready, missing, unverified or not applicable, and give me one next step. Do not enable or contact any integration.

With a local executable copy of the skill from `v0.20.0` or newer, use the [read-only checklist](../skills/career-copilot/references/onboarding.md#read-only-readiness-checklist). From the skill directory: `python3.11 -B scripts/onboarding.py --workspace "$WORKSPACE" readiness --lang en`. It does not require Obsidian or connected accounts. A registered CV and a reviewed CV are separate; confirm review only after checking the current file yourself.

If the chat stops or says it saved something you haven't verified, resume using the same workspace and check the actual saved state before repeating the request. For Hermes, see [resume and check your next step](HERMES.md#resume-and-check-your-next-step). The checklist uses the saved data, not the chat's summary.

If the assistant says “I'll read it” but shows no result, don't treat the CV as reviewed or the proposal as saved. After authorizing the read, give the exact local path and ask it to run the step now and report what it actually read or saved. If it still shows only a promise, use the [terminal CV walkthrough](../skills/career-copilot/references/cv-first-onboarding.md#terminal-walkthrough) in the same workspace; check its saved state before starting anything over.

### What it can and can't do with a CV

- **Draft and refine in conversation.** Ask for a clearer summary, less repetition, or better wording for a real achievement. Confirm dates, titles, scope, and results yourself. For a CV, the [story bank](../skills/career-copilot/references/story-bank-and-career-direction.md) selects only confirmed stories marked shareable.
- **Use a CV as context.** With authorized local file reading, onboarding can propose profile facts from `.pdf`, `.docx`, `.txt`, or `.md`. It distinguishes what the file says from inferences that need confirmation. It does not modify the original.
- **Review a CV for a specific job.** The [optional local review](#78-prepare-materials-for-this-opportunity) needs a job-requirements matrix. It returns private recommendations, not a rewritten CV.
- **Start with a blank editable template (from `v0.21.0`).** Copy the [English Markdown template](../skills/career-copilot/templates/base-cv.en.md) or the [Spanish version](../skills/career-copilot/templates/base-cv.es.md) into a private folder outside Git. Use a new filename rather than replacing a CV. Fill in facts you can support and delete unused fields and sections. See the [editing notes and design reference](../skills/career-copilot/references/cv-first-onboarding.md#start-with-a-blank-base-cv).
- **Not part of onboarding:** it does not create a filled CV file, export a document, or apply edits automatically. You edit and approve your copy.

### Choose the route that fits your CV

- **Current CV:** give access only if you agree to how it will be processed. Review proposed facts before they are stored.
- **Outdated CV:** keep what you can still confirm. List what changed in responsibilities, dates, projects, training, and results. Ask for suggested revisions for a copy. If you can't support a number, use an accurate non-numeric description or omit it.
- **No CV, or you don't want to use the old one:** use the blank template above without uploading anything or connecting an account. Start with your target roles, relevant experience, what you did and what changed, and relevant education or skills. Projects, internships, or volunteer work count as evidence when honestly described. Write your own text or ask for a draft based on facts you choose to share.
- **Scanned or unreadable CV:** if suitable local OCR is available and you approve it, use it. Otherwise, transcribe the useful portions or create a text version. Don't upload the original to a separate extraction service just to continue.

The template uses one column: **contact → name → experience → leadership and activities → education → skills and interests**. If education is your strongest qualification, you can move it earlier. Follow the employer's requested file format. Before sending, copy the exported text to a plain-text editor and check that titles, dates, and sections are present and in order. This can catch reading problems; it cannot predict how a particular ATS will interpret the file.

**Optional: export a reviewed Markdown base CV to a new, editable DOCX.** This is separate from onboarding and is available in `v0.23.0` or newer. From the skill directory, with `WORKSPACE` set to your existing private directory outside Git:

```sh
python3.11 -B scripts/cv_export.py --workspace "$WORKSPACE" --cv cv-base.md --output cv-editable.docx --lang en
```

This only previews the operation. Use your own file names, review the source and destination, then run the same command with `--write` and type `EXPORT` if you want to create that exact copy. It will not overwrite the source or an existing file, send the DOCX, or touch the tracker. It does not convert PDFs or check the truth of your CV. See the [local export reference](../skills/career-copilot/references/base-cv-docx-export.md) for supported formatting and how to check the result.

With `v0.22.0` or newer, use the [standalone local format check](../skills/career-copilot/references/requirement-matrix-and-cv-review.md#standalone-local-format-check) on a CV you authorize inside your private workspace. From the skill directory: `python3.11 -B scripts/cv_format.py --workspace "$WORKSPACE" --cv cv-final.docx --lang en`. Use the name of your own file. The check reports extraction, possible layout problems, and what it could not verify. It does not upload the file, require a vacancy or matrix, give an ATS score, or certify compatibility. Use the separate job-specific review to compare evidence with a particular vacancy.

Confirm your target roles, level, strengths, professional evidence, at least one eligible country or location, and how the private tracker may be updated. Compensation, target companies, and integrations are optional. In the same workspace, you can resume a saved checkpoint. You're ready for this guide's personalized steps when your CV is reviewed, required questions are complete, and the profile and rules are saved. Finalizing onboarding does not modify the tracker.

**What the software requires:** [onboarding](../skills/career-copilot/references/onboarding.md) allows you to finish with manual answers if you have no CV; it does not require you to create one. If you say you have a CV, register its local path before using `cv-skip` to continue manually when text extraction is unavailable. Reviewing a base CV before asking for personalized recommendations is a rule of this guide, not an automatic software gate.

### Optional: choose where to look for jobs

During onboarding, once you've confirmed the roles and countries or cities you're targeting, ask Career Copilot to suggest where to look. It can also use the industries, work arrangements, and target companies you chose to share. This step requires an executable copy that includes [Radar source discovery](../skills/career-copilot/references/onboarding-radar-sources.md#english); it isn't available in `v0.23.0`.

1. **Review the search before it runs.** If your host supports public web search, Career Copilot can look for job boards and employer career sites with your permission. It doesn't send your CV, name, or contact details in the queries. If public search is unavailable or you decline, use the local catalog and links you supply, or skip this step.
2. **Choose which sources to keep.** Job boards and company career pages are links **for you to explore**. The Radar can read **verified public Greenhouse or Lever boards** automatically when you request a search. A suggested source doesn't mean there is a suitable opening or that you're eligible to apply.
3. **Preview, approve, and check what was saved.** Career Copilot saves only the sources you approve in `radar-sources.json` in your private workspace. Ask it to read back the saved list of manual and automatic sources. A proposal in chat isn't a saved configuration. Saving sources doesn't start a schedule, change an existing one, update your tracker, or apply for jobs.

> Using the roles and locations I confirmed, suggest where I can look for jobs. Show me the public search queries before you run them and ask for my permission. Keep links I can explore separate from boards the Radar can read. Show what would be saved and wait for my approval. After saving, read back the saved list. Don't schedule a search or change my tracker.

## 6. Set your working permissions

In the permissions phase of onboarding, start with `ask` for the **private local tracker** and `draft_only` for **external actions**. `deny` or `allow` are other tracker choices; they do not grant permission to write to a Sheet, apply for a job, or send a message. In `draft_only`, you can request authorized reads and review drafts without enabling external changes. `confirm_each_external` is advanced, applies only to operations the product supports, and requires fresh authorization for the exact action, destination, and content. See [privacy and action modes](PRIVACY.md) and your host guide before using a persistent lock.

> Review the permissions for my private workspace. Keep `draft_only`, ask before updating my local tracker (`ask`), and leave integrations off. First show me what is saved and what you would change. Wait for my confirmation; don't change the tracker or take external actions.

Confirm the onboarding status; once finalized, ask the assistant to read back `profile.yaml` and `rules.yaml`. If it can't read them, verify them locally. A chat acknowledgment does not prove settings changed.

## 7. Turn your experience into a real next step

Prepare your first STAR story before searching actively. If an opportunity is already in front of you, don't wait to finish a whole story bank. Paste the prompts into your private Career Copilot session, replacing the angle-bracket placeholders with your own information. If a tool or source is unavailable, ask the assistant to say so and separate suggestions from what it actually checked.

### Shortcut: I already have a job posting or an interview

> I already have <a job posting or interview>. Use my reviewed base CV and the description I provide. Find one important requirement, one experience I can talk about, and one question to resolve an unknown. If you can't verify that the job is still open, say so. Don't contact anyone or update my tracker.

### If you don't have a target role yet

> I don't know which roles to look for yet. Show me how to use the local exploration command with my reviewed base CV. Don't read my CV in this chat or save anything for me.

Run the [local workflow](../skills/career-copilot/references/role-exploration.md) yourself in a private terminal on a Mac with the on-device model available. The tool verifies two excerpts you select against your reviewed CV and proposes role hypotheses, not a fit verdict. Choose A, B, both, or neither; saving the exact preview requires a separate confirmation. Resume in the same private workspace without reopening your CV. The plan is local and unencrypted; it doesn't store the conversation or change the tracker.

**Without the on-device model:** In a private note, make two entries: **Possible role → fact I can point to in my reviewed CV → how it might transfer → what I don't know → one action to check it.** Keep the one or two actions you choose, not a copy of the CV or the full comparison. For example, compare two job descriptions for that role and note whether they require budget ownership or coordination only. If you can support only one route, leave the second blank. This manual route does not create a Career Copilot saved plan or require an account.

### 7.1 Decide what you're looking for

> Review the goals I confirmed. Ask which roles, level, locations, and working arrangements I want. Separate must-haves, preferences, and undecided items. Show me the proposed criteria before saving them; don't make an optional preference a hard filter.

### 7.2 Collect the evidence you can stand behind

> Using only my base CV and approved private inputs, help me identify achievements relevant to <role>. For each one, separate what I did, what result I can support, and what remains unknown. Don't invent numbers or edit my CV.

### 7.3 Prepare your first STAR story

STAR stands for **Situation, Task, Action, Result**. Start with something real. A story should sound like you, and it should be clear which actions and results were yours. Keep confidential details out of versions you intend to share.

> Help me turn <an experience I'll describe> into a STAR story. Ask about the situation, my responsibility, my actions, and the result one at a time. Flag missing evidence and confidential details. Show me the draft, but don't mark it confirmed or save it to my story bank until I review it and ask you to.

Reviewing a proposal, confirming it, and [saving it to the bank](../skills/career-copilot/references/guided-story-capture.md) are separate steps.

Use the checklist's **reusable** count to verify your first saved STAR. The bank can also contain facts imported from a reviewed profile; a fact without situation, task and action is not a reusable story. A STAR is recommended before active searching, not required for personalized recommendations based on your reviewed CV.

### 7.4 Prepare reusable materials

> Using my reviewed CV and confirmed shareable stories, suggest a short professional summary and the strongest achievements for my general CV. Tell me what supports each change. Keep the original intact so I can decide what to copy into a new version.

**Optional: review one LinkedIn profile section in your own terminal.** With `v0.23.0` or newer, run the [guided profile review](../skills/career-copilot/references/linkedin-profile-review.md) from the skill directory:

```sh
python3 -B scripts/linkedin_profile_review.py --section headline --lang en
```

Use `--section about` for About or `--section experience` for the bullets of one past role. Enter only text you choose to review, then select wording you confirmed and cleared for sharing. Compare it with the current section and keep, accept, or discard the draft separately. Accepting displays a copyable block, but does not save it or publish it. No login, scraping, model, CV or story-bank read is needed. Keep confidential details out of the terminal.

### 7.5 Find and evaluate a real job

Start with an official posting you found or a description someone sent you. If you [saved search sources during onboarding](#optional-choose-where-to-look-for-jobs), use the manual links or ask the [Radar to read the automatic boards you selected](../skills/career-copilot/references/radar-search.md). The Radar doesn't search arbitrary job boards. See the [advanced reference](QUICKSTART.md) for private imports.

> Evaluate this job <official link or description> against my confirmed profile. Separate requirements, direct evidence, transferable experience, gaps, and open questions. Say what you verified and what you couldn't check. Recommend whether it's worth pursuing and why. Don't apply or update the tracker.

**Optional: learn from a small sample you reviewed.** If your copy includes [Practice Evidence](../skills/career-copilot/references/practice-evidence.md), use the experimental terminal command with your own private JSON file. It shows how often each requirement you grouped appears in that sample, not what the market demands. Choose one practice only for a gap you confirm yourself. The command previews the plan without saving it or updating your tracker.

### 7.6 Record the next step

> Check my private tracker for <job link or ID>. Show the existing record or propose a new one with the confirmed status and next step. Don't write yet. If I later approve a local update, read the record back and confirm what changed.

Preparing an application is not submitting it. Follow the [tracker rules](../skills/career-copilot/references/tracker-schema.md) when recording a confirmed status.

### 7.7 Research the organization, role, and people

> Prepare a short brief for <organization and role> from sources you can access. Cite important facts and separate them from hypotheses. Don't assume someone is my interviewer without evidence. Don't contact anyone.

### 7.8 Prepare materials for this opportunity

The [optional CV review](../skills/career-copilot/references/requirement-matrix-and-cv-review.md) uses an authorized local CV and the private matrix for this job. It reads `.txt`, `.md`, and `.docx`; reviewing a PDF requires a local `pdftotext` binary. The report flags reading or layout issues and distinguishes direct evidence, transferable experience, confirmed gaps, and unknowns. It leaves the original intact, does not generate replacement wording, and does not test an employer's ATS. Ask separately for a conversational draft if you want suggested wording for a copy.

> Review my CV locally for <job link or ID>. Confirm the file and the correct requirements matrix first. If the matrix is missing, tell me what inputs you need. Separate readability issues, supported experience, and gaps. Give recommendations without editing the original or sending anything.

### 7.9 Decide whether to apply or contact someone

> Help me decide whether to apply, ask for an introduction, or wait. If you recommend contact, prepare a draft and show what I should verify about the recipient, channel, and purpose. Don't send, apply, or mark anything as sent or submitted.

**Optional local workflow: an introduction through someone you know (`v1.0.0` or newer; terminal route).** Start with a tracked opportunity and name someone you already know. Explain how you know them and why they may be able to introduce you; check their current connection to the company. You can [preview and record the request locally](../skills/career-copilot/references/ally-introductions.md). Review the draft and choose whether to approve the wording. Only you send it, if you decide to. An ally saying «I'll check» is not an introduction. Record the introduction only after the ally actually connects you, and a reply only after the person introduced responds. Reopen the same workspace to check the saved state. No suitable ally or no response? Continue directly; no automatic follow-up or tracker-stage change.

> For this tracked opportunity, I already know <ally> and can explain the connection. Use only the current Human Path evidence I provide. Preview a private draft that asks for an introduction, not a referral. Do not send anything, share my CV, or save a record without asking me to approve it separately.

### 7.10 Prepare for the interview or meeting

> I have <an interview or meeting> for <role>. Use the job description, the stage I confirm, and my approved stories. Choose one story to practice, ask one question at a time, and suggest questions I can ask. Label uncertain details about the meeting or interviewer.

**Optional: rehearse one behavioral question in your own terminal (experimental).** This runs without an agent, model, job posting, or workspace. Run this from the repository root with `v0.23.0` or newer:

```sh
python3 -B skills/career-copilot/scripts/interview_rehearsal.py --lang en
```

Mark excerpts by number or copy them from your answer; press Enter to leave a criterion unmarked. You'll get one follow-up and a side-by-side comparison after your second try. This is self-review, not a rating or a verification of your claims. See the [local rehearsal reference](../skills/career-copilot/references/interview-rehearsal-prototype.md) for limits. Use it before the interview, not during it, and omit confidential details from your terminal.

### 7.11 Debrief and learn

> Help me review <the interview or meeting>. Separate confirmed facts, impressions, explicit commitments, and open questions. Suggest one lesson and, if useful, draft a follow-up. Don't change the tracker or send anything.

**Optional (`v1.0.0` or newer): [save an interview evidence gap](../skills/career-copilot/references/debrief-star.md).** If a question you were asked lacked a defensible example, select that question and approve a private pending item. Resume it later, link an existing confirmed story, draft and separately confirm a new one, or close without a story. Saving the gap is not saving a story. Use the private terminal workflow; the tracker and CV stay unchanged.

### 7.12 Review an offer before you decide

Use the offer decision card when you have an offer and want to see what matters beyond base salary. Separate what the employer confirmed, what is still open, and what matters to you. A term you haven't verified isn't zero or a “no.” The card helps you review; it does not score or choose an offer.

1. Keep one copy of your offer record in your private workspace. Note its source and date, then check the role scope, manager and team, learning and career path, work arrangement, employment conditions, pay and benefits, and risks. For example: “Two days in the office” can be confirmed while travel expectations are still open. “I need predictable travel” is your priority, not a term of the offer.
2. If your copy includes the [offer decision card](../skills/career-copilot/references/offers-and-negotiation.md#read-only-offer-decision-card), try this from the skill directory. If `python3.11` isn't available, use `python3` only if `python3 --version` shows 3.11 or later. This uses a fictional record; for your own review, replace the example path with the path to the private JSON instead. This view is not in the `v0.25.0` download.

   ```sh
   python3.11 scripts/pipeline.py --offer-negotiation examples/synthetic/offer-decision.json --offer-decision en
   ```

3. Check that the card shows confirmed terms, unknowns, your priorities and any questions you listed. If the start date or who controls the budget would change your decision, write a specific question. Update the private record yourself once you verify the answer, then rerun the card. If the command rejects the file, check the path and JSON format or use the manual option below. The script reads only the file you specify and prints the card in your terminal: no account, model, saved card, tracker change or external action. Keep the output out of shared terminals and chats.

**Without the command:** In a private note, write one line for each topic: “Confirmed or still open / my priority / what would change my decision / question to ask.” Use that note to decide what you want to clarify or discuss. Career Copilot doesn't send a question or accept, decline, or sign the offer for you.

## 8. Review before acting outside your workspace

> Review this draft for <recipient and channel>. Flag unsupported statements, private details I don't need to share, and anything uncertain about the recipient or timing. Give me a version to review. Don't send it or record it as sent.

If you act yourself, confirm what happened before asking to record it. A supported adapter write is separate: review its exact plan and confirm the destination, content, and operation. An approved draft or an authenticated account is not that authorization.

## 9. Maintain your setup and get help

> Help me check Career Copilot in <host>. Tell me which version you can confirm, whether the skill is available, and whether it is using the private workspace I chose. Separate installation, path, and permissions problems. Point me to the next documented step; don't reinstall, update, or delete anything.

Follow the instructions for your host when updating or removing it. Keep your private workspace separate from software removal. If you need a backup, use the [encrypted backup instructions](../skills/career-copilot/references/encrypted-backups.md) and verify you can restore to a new location before relying on it. Keep recovery keys and passphrases out of chat.

## 10. Add optional integrations only when useful

You don't need an integration to finish the main workflow. Confirm that your host can run the local adapter. The [adapter reference](ADAPTERS.md) owns command syntax and approval steps. For the legacy Gmail and Sheets adapters, use the [Google Workspace CLI setup](https://github.com/googleworkspace/cli#authentication); authorize it yourself, confirm the account, and choose the narrowest available permissions. `gws --help` confirms the CLI is available, not that it can read your account. Never paste tokens or OAuth codes. Don't switch out of `draft_only` just to test a read. The candidate inbox below uses separate, dedicated authorization.

### 10.1 Gmail — optional

**Optional inbox by rules (`v1.0.0` or newer).** In the [dedicated reader guide](../skills/career-copilot/references/gmail-inbox.md), try `plan` with fictional rules before authorizing any account. For a real read, use its separate read-only OAuth route from a private terminal, not the legacy adapter's authorization below. It checks the account and date window, reads headers first, and extracts only eligible text on request. Review alerts or a confirmed scheduled interview offline. You can approve selected changes to the local CSV; Gmail remains read-only.

**Why use it:** find an interview or recruiter thread without retyping the context. **First check:** after you authenticate, search one known subject in a narrow date range. This initial search can identify matches without reading message bodies; no matches are not the same as an authorization error.

> Using the account I just authorized, search only for <known subject> in the last <number> days and report whether there are matches, with a limit of three. Don't open bodies, mark messages as read, or save results. Distinguish no matches from no access or no execution.

No sending, replying, forwarding, or creation of Gmail drafts is provided. Marking as read is an advanced write, not part of connection. **Without Gmail:** read your own mail and share just the relevant fact in private. To stop using the adapter, stop invoking it and review the scope of any credential before revoking access shared with other tools.

### 10.2 Obsidian — optional

**Why use it:** keep research, interview notes, and lessons in your own notes folder. **First check:** select a private local vault and an approved Markdown source, then preview the relative destination and plan. This workflow does not require an Obsidian login. A preview changes nothing; adapter writes have their own approval and path rules and are blocked in `draft_only`.

> Preview a note in my confirmed private Obsidian vault. Use the local Markdown file I choose and the relative destination <folder/Note.md>. Show the relative destination and whether the adapter returned `dry_run`. I'll review the source Markdown and check the destination separately; the adapter's preview does not show the text or detect a replacement. Don't write or use `--apply`.

**Without Obsidian:** keep artifacts in your workspace or copy a reviewed note manually. Stop passing the vault path to the adapter when you no longer need it; that does not delete notes.

### 10.3 Google Sheets — optional

**Why use it:** compare specific rows when you already maintain a private spreadsheet. **First check:** choose one spreadsheet and a small range and compare the result with what you see on screen. Successful read access does not switch the tracker to Sheets or authorize a write. `sheets-reconcile` plans in read-only mode; `sheets-reconcile-apply` is a separate command with its own preview and approval rules.

> Use `sheets-read` on only the spreadsheet ID I supply privately and <tab and a small range, e.g. Jobs!A1:C3>. Tell me whether the headings match what I expect. Don't write, sync my tracker, or repeat the spreadsheet ID in your summary.

**Without Sheets:** stay with the private `tracker.csv` or update a separate sheet yourself after review. To stop using Sheets, stop invoking the adapter and decide where you will keep recording opportunities. Don't delete the sheet or revoke a shared credential without reviewing what else uses it.

## Request a feature

1. [Search existing GitHub issues](https://github.com/ricardo588/career-copilot/issues?q=is%3Aissue). If one matches, add your use case there rather than opening a duplicate.
2. [Open the feature request form](https://github.com/ricardo588/career-copilot/issues/new?template=feature-request.yml) with your GitHub account. In English or Spanish, explain what you were trying to do, what got in the way, and what would help. Your host and version are optional.
3. Review the text and submit it yourself. **Issues are public:** use a fictional or anonymized example, not your CV, recruiter emails, tracker data, credentials, or private links. Career Copilot can help draft text, but does not publish it for you. Submitting a request does not commit the project to implementing it.
