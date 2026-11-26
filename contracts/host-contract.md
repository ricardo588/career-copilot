# Host portability contract

Versión en español: [host-contract.es.md](host-contract.es.md).

This contract governs any future Career Copilot host adapter. It is deliberately stricter than Markdown compatibility: a host that can read `SKILL.md` is not executable support.

## Support taxonomy

- `executable_verified`: a concrete adapter has passed all evidence and local lifecycle gates below.
- `package_compatible_pending`: a format or existing local package may fit, but no clean lifecycle proof exists.
- `native_adapter_required`: the host needs a host-specific adapter or layout before it can be tested.
- `guide_only`: the host may explain the workflow but must not claim local execution or private-workspace access.
- `not_prioritized`: no support commitment or compatibility claim.

A marketplace/distribution entry records a possible or existing mechanism only. It is neither publication nor marketplace admission.

## Executable gate and evidence

An entry may use `executable_verified` only when its matrix `conformance` object has `lifecycle_status: "passed"`, a truthy result for every lifecycle step, and a reviewable local artifact or test reference for every key below:

| Criterion | Required evidence |
| --- | --- |
| Private workspace | A test proves the chosen workspace is outside the clone and every Git repository. |
| Safe initial mode | A test or manifest proves `draft_only` is the initial external-action mode. |
| Exact human authorization | A test demonstrates no external action occurs without the current, exact human authorization. |
| Distribution privacy | A local scan of the distributed tree proves it has no credentials, candidate data, private workspace state, or secrets. |
| No implicit first use | Clean install and first use complete without implicit network traffic, login, telemetry, external action, or workspace creation. |
| Safe removal | A remove test proves the adapter/package removal leaves the external private workspace intact. |

The required matrix evidence keys are defined in `contracts/conformance.py`: `private_workspace_outside_git`, `draft_only_default`, `exact_human_authorization`, `no_private_distribution_data`, `no_implicit_first_use`, and `removal_preserves_workspace`.

## Lifecycle boundary

The common lifecycle is `install`, `discover`, `synthetic_operation`, and `remove`. It uses only synthetic files. `contracts/conformance.py` exposes `run_lifecycle_check()` so a future adapter can supply real, host-local operations in that order. The shared suite does not install hosts and therefore never upgrades an uninstalled host to verified.

## Phase 0 boundary

Phase 0 validates the matrix, the evidence gate, and core safety invariants offline. It adds no adapter, runtime, MCP, hook, network request, telemetry, dependency, permission, account, marketplace submission, or publication.
