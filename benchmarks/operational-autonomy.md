# M7.1 evaluation

Authoring environment: Linux/Python 3.13.5. Nine new operational tests passed using the original M7 controller (blob verified), synthetic subprocesses and mocked Codex CLI runner. The earlier M7 suite remains unchanged; Windows M7 was user-reported passed. Actual Codex CLI unavailable in authoring environment; no live model calls, token use or provider compatibility claimed.

## Live pilot (pending)

Use a disposable, isolated, non-production workspace, fixed criteria and pre-reviewed policy. Confirm CLI version and effective developer/reviewer permissions, CLI authentication, no unrelated credentials/connectors and descendant cleanup. First generate and preview, then explicitly approve one bounded task. Record actual commands, exit codes, checkpoint chain, all private JSONL event locations, elapsed time, attempts, corrections, intervention, results and model/effort. Intentionally test a synthetic interrupted segment, inspect state, and authorize one resume with matching hashes. Record cumulative usage only when the runtime supplies reliable non-overlapping metrics; absent metrics are unknown. M8 aggregates. Do not publish raw logs or claim cost savings from synthetic tests.
