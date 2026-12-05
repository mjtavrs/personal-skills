# M10 — Codex-first distribution acceptance

M9 was merged; user reported its tests passed. M10 prioritizes Codex on Windows and macOS. Claude files and its headless adapter are experimental and are not prerequisites for Codex adoption. Six mocked Python adapter tests passed on Linux; real Claude execution, account setup and permission verification are explicitly deferred.

The distribution workflow runs on Linux, Windows and macOS, covering the 18 synthetic distribution cases, role/skill validators, the six mocked Claude adapter cases, and an actual pinned Codex catalog install into a disposable directory. The workflow is a subset of the repository's full test gates, not a live agent test. Do not claim the matrix passed until actual job results are available. The author's environment could not clone GitHub (DNS failure); distribution results must be verified from CI or the local checkout.

## Pilot

1. On Windows and macOS, record Git/Node/Python versions, run npm run test:distribution and node tooling/distribution/smoke.mjs.
2. Run migrate --dry-run on a consumer before installation. Back up existing instructions and skill directories. Review legacy, duplicates and migrationCandidates; retain customizations and remove obsolete discovery copies only manually after review.
3. Install the Codex profile with an exact reviewed commit, preview first, then explicitly apply. Check doctor and reconcile the existing AGENTS.md with the managed guide. Confirm no unrelated config changed.
4. Preserve pinned bytes in consumer Git checkouts, including LF for managed text. Verify a fresh checkout with doctor before running tools.
5. Start a new Codex session and verify actual skill/role discovery, tool availability, permission boundaries and a bounded synthetic task.
6. Adopt the toolkit in a new consumer only after review; start with direct workflow before enabling headless autonomy. Track observed metrics and missing usage rather than claiming savings.

No live model calls, remote package publication, or production consumer edits are authorized by this protocol.
