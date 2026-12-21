# Career Copilot 0.25.0 — Job inbox pilot, confirmed milestones and conversion report

Spanish version: [docs/es/ROADMAP-0.25.0.md](es/ROADMAP-0.25.0.md).

[GitHub Release v0.25.0](https://github.com/ricardo588/career-copilot/releases/tag/v0.25.0). The Codex Desktop ZIP is a preview: the bundled CLI path is tested; the graphical installation flow has not been verified with this ZIP.

- **Conversion report (#63, experimental).** Run the [local, read-only terminal report](../skills/career-copilot/references/conversion-report.md) against confirmed search events. It counts submissions, interviews and offers in explicitly dated cohorts and displays rates only when coverage and outcomes are resolved. If a later confirmation changes the known submission inventory, the observed counts remain visible but the rates are withheld until coverage is reviewed again.
- **On-device role exploration (macOS).** The optional Apple system model runs through `/usr/bin/fm` with an explicit empty environment rather than inheriting variables from Career Copilot. Only the excerpts approved for role exploration are passed on standard input. This does not add a sandbox or enable cloud inference. The manual route is unchanged.

- **Job inbox pilot (synthetic only).** The [offline inbox](../skills/career-copilot/references/gmail-inbox-pilot.md) previews matches, proposed tracker changes and requested candidate actions. It never connects to Gmail; a reviewed local plan and separate approval are required for tracker changes.
- **Factual search closure (OP-09).** The [local companion history](../skills/career-copilot/references/factual-close.md) distinguishes receipt, confirmed acceptance and actual start without inferring stages or closing other opportunities.

The conversion report does not migrate the event ledger or write to the tracker or weekly review. Existing [backup and rollback guidance for the first Job Radar write](ROADMAP-0.24.0.md#upgrading-and-going-back) still applies. No real mailbox integration, marketplace update, or new host support is included in this candidate.