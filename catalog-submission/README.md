<a name="local-catalog-submission-preparation"></a>

# Updating the Hermes catalog entry

The [catalog package guide](../docs/PLUGIN_MARKETPLACE.md) describes what is currently published. This directory does not contain a catalog entry or a payload for submission.

<a name="generate-a-future-entry-only-after-explicit-authorization"></a>

## Prepare a new pin only after approval

1. Identify an authorized public release. Resolve its full commit using `git rev-parse <released-tag>^{commit}`. The tag and a forty-character SHA serve different purposes; the upstream entry must use the full SHA.
2. Validate that exact checkout with `hermes plugins doctor <path> --ci`. The package is skill-only and does not require dependency installation.
3. In an authorized Hermes catalog checkout, prepare a one-entry diff for `plugin-catalog/career-copilot.yaml`. Match the quoted version and SHA to the approved release and pin `docs_url` to the same commit. Preserve the disclosure and check it against the release and the [host contract](../contracts/host-contract.md).
4. Review the exact diff, pinned-source validation, and disclosure with the maintainer before submitting. A repository release or local validation alone does not update the catalog.
5. After a separately authorized upstream change, verify the actual entry, version, and pin by readback. Verify the install or search surface separately before claiming it was tested.
