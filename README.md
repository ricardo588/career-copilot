# Career Copilot

<p align="center">
  <img src="assets/career-copilot-wordmark.png" alt="Career Copilot" width="800">
</p>

Versión en español: [README.es.md](README.es.md).

Privacy-first, local-first job-search operations for AI-agent hosts. Hermes Agent, Claude Code, OpenClaw and Codex have completed isolated local lifecycle verification. Claude Code has a hash-verified, skill-only marketplace builder and no claimed official directory listing. OpenClaw's verified local path uses its managed skill root; its installed CLI does not accept the newer local-path installer syntax. Codex has an Apache-2.0 local marketplace builder and a gated lifecycle; ChatGPT remains guidance-only. See [agent hosts and portability](docs/AGENT-HOSTS.md).

## How Career Copilot helps your job search

Career Copilot turns a scattered, high-stakes job search into a private and reviewable operating system. It helps you clarify what you want, preserve evidence for each opportunity, compare requirements against confirmed experience, and prepare tailored materials without treating guesses as facts.

It keeps the human in control: it distinguishes confirmed information from hypotheses and drafts, keeps your private workspace out of the repository, and defaults to no external actions. Instead of silently applying, contacting people or changing a tracker, it prepares the exact research, decision material and drafts you can review and approve.

Use it to resume a long-running search without losing context, identify what still needs verification, prepare for conversations and interviews, and learn from each cycle—whether you work through Hermes, Claude Code, OpenClaw or a supported local host. ChatGPT can guide the same process, but does not execute your local workflows.

## Capabilities

- Resumable conversational onboarding with private checkpoints
- CV-first onboarding that locally extracts supported facts and asks the user to confirm or correct them
- Optional target companies plus transparent, editable job-portal coverage suggestions based on declared role family, seniority, industry, eligible geography, work mode and employment type
- Private, read-only JSON/CSV vacancy-export shortlist generation with selected-source, freshness and canonical-URL validation; it never queries a portal or changes a tracker
- Candidate-specific vacancy evaluation using verified evidence
- Per-opportunity cited requirement-to-evidence matrices plus opt-in local CV review
- Private, evidence-backed target companies with independent company/Human Path freshness clocks
- Configurable read-only weekly campaign review with distinct drafts, approvals, attempts, outcomes and learning
- Private structured story bank with provenance, explicit unknowns and reusable evaluation/interview/CV views
- Optional career criteria and candidate-approved departure narrative with facts, interpretations and preferences kept separate
- Human Path research for current contacts, recruiter/poster and hiring manager
- Structured relationship intelligence with role, influence, strength, evidence freshness and independent authorization
- Selective weak-tie reconnection with a private per-cycle cap, relationship context and no job/referral request in the first draft
- Evidence-led positioning from confirmed scope, leadership action and outcome proof points
- Informational-meeting prep/outcome records and fact-separated post-interview debriefs with draft-only follow-up
- Private offer records, source-dated total-package comparison and negotiation drafts with exact authorization boundaries
- Interviewer intelligence from sourced facts with hypotheses kept separate
- Canonical deduplication and local CSV tracking
- Independent vacancy and Human Path verification clocks with conservative legacy migration
- Synthetic profile → vacancy → tracker → interview demo
- Optional dry-run-first Google Sheets, Gmail and Obsidian adapters
- `draft_only` by default, explicit `confirm_each_external` opt-in, and lockable profiles
- Explicit guardrails for messages, applications and public actions
- Automated privacy, installation and functional tests

## Privacy model

The repository contains methodology, empty templates, deterministic scripts and synthetic fixtures only. Candidate CVs, story banks, career preferences, contacts, compensation, emails, memories, sessions, credentials, IDs and live trackers belong in each installer's private workspace and are never committed.

Do not export a personal host profile to distribute this project. The repository distributes only its portable core and host adapters; a Hermes profile distribution is available as one optional adapter.

## Documentation

- [Installation overview](docs/INSTALL.md) — commands, updates and removal per host
- [Agent hosts and portability](docs/AGENT-HOSTS.md) — supported-host boundaries and setup model
- [Claude Code distribution](docs/CLAUDE_CODE.md)
- [Codex distribution](docs/CODEX.md)
- [OpenClaw distribution](docs/OPENCLAW.md)
- [Hermes Agent distribution](docs/HERMES.md)
- [Non-technical quickstart](QUICKSTART_NONTECH.md) — one-liner, macOS .command, step-by-step guide
- [Quickstart](docs/QUICKSTART.md) — developer quickstart
- [Synthetic demo](docs/DEMO.md)
- [Optional adapters](docs/ADAPTERS.md)
- [Privacy and threat model](docs/PRIVACY.md)
- [Hermes Marketplace plugin package](docs/PLUGIN_MARKETPLACE.md)
- [Troubleshooting](docs/TROUBLESHOOTING.md)
- [Optional Obsidian Kanban Projection 0.9 design brief](docs/ROADMAP-0.9.md)
- [Strategic Onboarding 0.9.1 release brief](docs/ROADMAP-0.9.1.md)
- [Private Vacancy Discovery 0.10.0 release brief](docs/ROADMAP-0.10.0.md)
- [Portal Catalog Evidence 0.10.1 release brief](docs/ROADMAP-0.10.1.md)
- [Integrated Safe Acquisition Scope 0.11.0 roadmap](docs/ROADMAP-0.11.0.md)
- [Portable Agent Skills and Provider Selection 0.12.0 roadmap](docs/ROADMAP-0.12.0.md)
- [Community Skill Distribution 0.15.0 release brief](docs/ROADMAP-0.15.0.md)
- [Hermes skill-path compatibility release 0.18.0](docs/ROADMAP-0.18.0.md)
- [Claude Code marketplace directory preparation release 0.19.0](docs/ROADMAP-0.19.0.md)
- [Immutable multi-host documentation release 0.19.1](docs/ROADMAP-0.19.1.md)
- [Codex local lifecycle release 0.19.2](docs/ROADMAP-0.19.2.md)
- [Versioned portal coverage catalog](skills/career-copilot/references/portal-catalog.md)
- [Explicit acquisition and action contract](skills/career-copilot/references/acquisition-and-actions.md)
- [Transactional Gmail Triage 0.8 design brief](docs/ROADMAP-0.8.md)
- [Operational Tracker 0.7 design brief](docs/ROADMAP-0.7.md)

### En español

- [Instalación](docs/es/INSTALL.md)
- [Guía rápida para no técnicos](QUICKSTART_NONTECH.es.md)
- [Inicio rápido](docs/es/QUICKSTART.md)
- [Demo sintética](docs/es/DEMO.md)
- [Adaptadores opcionales](docs/es/ADAPTERS.md)
- [Privacidad y modelo de amenazas](docs/es/PRIVACY.md)
- [Paquete de plugin para Hermes Marketplace](docs/es/PLUGIN_MARKETPLACE.md)
- [Solución de problemas](docs/es/TROUBLESHOOTING.md)

## Install by host

Career Copilot has one portable core and four executable host routes. Choose one guide; do not use a command from one host as an installation command for another.

| Host | Installation route | Guide |
|---|---|---|
| **Claude Code** | Public Git-hosted marketplace artifact | [Claude Code](docs/CLAUDE_CODE.md) |
| **OpenClaw** | Canonical core copied to the target agent workspace `skills/` directory | [OpenClaw](docs/OPENCLAW.md) |
| **Hermes Agent** | Isolated profile from a pinned local checkout | [Hermes Agent](docs/HERMES.md) |
| **Codex** | Local, generated skill-only marketplace; executable lifecycle verified | [Codex](docs/CODEX.md) |
| **ChatGPT** | Guidance only; no local execution claim | [Host boundaries](docs/AGENT-HOSTS.md#local-host-boundary) |

The current released core is [`v0.19.2`](https://github.com/ricardo588/career-copilot/releases/tag/v0.19.2). Start with the [installation overview](docs/INSTALL.md) for exact commands, update and removal steps.

### License and marketplace boundary

Career Copilot source and its generated artifacts are **Apache-2.0**. A route that applies another license is not supported. In particular, ClawHub's current skill-format documentation declares `MIT-0`, so ClawHub must not be presented as an Apache-2.0 installation or publishing route. The public Claude Code Git marketplace is distinct from Anthropic's official Directory; a provider directory listing requires separate admission.

## Local development

Portable-core requirements: Git and Python 3.11+. Hermes Agent 0.20.0+ is required only for the Hermes adapter and its profile-install verification.

```bash
python3 scripts/validate_bundle.py
python3 -m unittest discover -s tests -v
hermes profile install . --name career-copilot-test
```

Run the no-account end-to-end demo:

```bash
OUTPUT_DIR="$(mktemp -d)/career-copilot-demo"
python3 skills/career-copilot/scripts/run_synthetic_demo.py --output-dir "$OUTPUT_DIR"
```

## Historical release notes

Version 0.15.0 makes the public community-skill route explicit and verifiable without changing Career Copilot's execution model: its skill metadata now declares Apache-2.0, and the documentation distinguishes the portable skill from the complete Hermes profile distribution. It does not claim an official Marketplace listing, add a plugin, enable automatic external actions, or move candidate workspaces into the repository. Version 0.14.0 adds a read-only local LinkedIn connections-export clue importer that emits JSON to stdout, never writes an artifact, and keeps discovery, identity review, current-employment verification and contact permission separate. Version 0.13.0 adds read-only guided STAR capture with an explicit confirmation boundary and guided interview-logistics intake that preserves confirmed facts, hypotheses and unknowns before existing research/brief workflows. The planned LinkedIn connections-export-to-Human-Path capability is explicitly deferred. Version 0.12.1 corrects the documentation so the portable core is presented as the product and Hermes as one optional executable adapter. Version 0.12.0 adds a portable skill contract for Hermes, Claude Code and OpenClaw, plus a guidance-only package for ChatGPT. It also adds deterministic local provider selection for Mexico, Latin America, United States and remote work. Greenhouse and Lever remain the only integrated, explicit public reads; every other recommendation is coverage-only guidance, never a market ranking or a live-vacancy assertion. Version 0.11.0 retains explicit, read-only public acquisition for candidate-confirmed Greenhouse and Lever feeds, provider-specific normalized freshness, local catalog-freshness auditing, and draft-only external-action plans. It validates private output paths before any GET, rejects redirects, and accepts only documented provider-hosted job-page URLs; it never searches, authenticates, follows application URLs, submits applications, writes a tracker or contacts people. It retains v0.10.1 dated portal-catalog evidence. It retains transactional Gmail triage and the optional, local Obsidian Kanban projection from v0.9.0. It extends v0.9.1 strategic onboarding with transparent, user-editable job-portal coverage suggestions derived from declared role family, seniority, industry, eligible geography, work mode and employment type. The local catalog is a coverage heuristic, not a current market-performance ranking; its dated evidence and maintenance boundary are published in the [versioned portal coverage catalog](skills/career-copilot/references/portal-catalog.md). It also introduces private read-only JSON/CSV vacancy-export shortlisting: it accepts only an explicitly supplied local file, normalizes documented CSV headers and source labels locally, validates candidate-selected sources, posting freshness and canonical URLs, removes canonical duplicates, and preserves candidate context for later evaluation without declaring a match. It does not query portals, retrieve live vacancies, write the tracker, submit applications, contact people, or perform any external action. Target and portal choices and shortlist reports remain private. Any Obsidian mutation still requires `confirm_each_external`, a reviewed current-plan hash, private workspace auditing, current preflight, atomic write, and verified readback. Google adapters require a separately installed and authenticated compatible `gws` CLI.

Licensed under Apache-2.0; see [LICENSE](LICENSE).
