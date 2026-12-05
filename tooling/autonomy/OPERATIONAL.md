# Operational autonomy — M7.1

Python 3.11+, standard library only. Existing M7 entry point remains available. M7.1 is a reviewed-contract compiler, checkpoint-aware controller and opt-in Codex CLI adapter. No installer, login, runtime isolation or model invocation occurs during tests.

## Set up once per project

Keep the controller and private evidence/contract directory outside the writable project, with operator-controlled permissions (Windows ACLs must be set separately). Prepare a disposable workspace, synthetic data and reviewed checks as in [M7](README.md). Adapt [autonomy-policy.json](../../templates/autonomy-policy.json) outside the project: replace all example commands and absolute paths, list mandatory protected files, and list the complete project checks. The orchestrator may propose a policy change but cannot approve it. Only actual executable paths, no shell wrappers, credentials or arbitrary model-generated commands. The adapter flags are not an OS isolation guarantee.

For a real Codex pilot, install and verify the actual Codex executable (not .cmd/.bat), version, help, login and effective permissions. The CLI is separate from the Cursor UI. Use separate dedicated authenticated CODEX_HOME directories for developer and reviewer; remove unrelated credentials, project MCP servers, hooks, plugins and other connectors, and verify actual restrictions before execution. The adapter passes --ignore-user-config (authentication still uses CODEX_HOME; other configuration layers may remain), --ask-for-approval never, workspace-write/read-only per role, agents.enabled=false and apps/plugins disabled, and requests network_access=false for sandboxed workspace writes. Never bypass sandboxing or grant extra roots. The model-service connection is still needed; inherited environment and project/admin configuration must be inspected independently. If the installed CLI rejects these flags or cannot enforce required restrictions, stop; do not weaken them. See [CLI reference](https://learn.chatgpt.com/docs/cli/reference), [config reference](https://learn.chatgpt.com/docs/config-file/config-reference), and [non-interactive mode](https://learn.chatgpt.com/docs/non-interactive-mode). Default model/effort resolve in the runtime (user config ignored); record them for M8.

The explicit --verified-pilot flag in the reviewed policy is an operator attestation, not an actual isolation test. Live model calls can consume quota or incur charges. Do not enable until the operator explicitly approves the pilot and verified isolation. The adapter captures private events.jsonl and stderr.log, validates structured final JSON via --output-schema and --output-last-message. Raw event logs may contain sensitive content; do not publish them. Named role TOMLs are guidance for interactive sessions; the CLI adapter uses distinct role prompts and separate invocations, not native named-subagent dispatch.

## Per-task workflow

The main Codex session writes [task-proposal.json](../../templates/task-proposal.json) from the approved scope, following the task-contract skill. Criteria and editable/protected paths must exist. New or deleted declared files are out of scope for this version. Iteration IDs are proposed from the reviewed M6 plan, not verified automatically against a dependency graph; missing/invalid IDs fall back to every policy check. A valid subset still needs impact review. The policy provides the executable argv, budgets and mandatory protections; keep it private and reviewed.

Example from a trusted toolkit checkout; create private output parent first:

```powershell
python tooling/autonomy/operational.py generate C:/work/project C:/private/proposal.json C:/private/policy.json C:/private/contract.json
python tooling/autonomy/operational.py run C:/work/project C:/private/contract.json C:/private/run-001
```

Generate creates a draft only; run without --execute previews. Review all paths, checks and effective permissions, then repeat run with --execute only after approval. T1 defaults: one correction, 600 seconds, 120 seconds per step. T2: three corrections, 1800 seconds, 300 seconds per step. Overrides come from approved policy and obey M7 hard bounds (0–3 corrections, 1–3600 seconds global, 1–900 seconds per step); T0 direct, T3 manual.

## Resume

A segment that ends normally writes checkpoint.json with status, reason, declared file hashes, last failure references, cumulative attempts/corrections/time and previous checkpoint link. Logs remain in each segment's private directory. A crash or external interruption before checkpoint write may not be resumable. Only known operational stops (budget/repeated failures/direct timeout or unavailable process) with intact protected bytes are eligible; boundary changes, invalid reports and other blockers need a new reviewed task. A timeout may leave descendants alive: inspect/stop them using the actual sandbox before resuming. Checkpoint hashes cover declared files and contract, not all workspace state or external dependencies; human inspection of the full workspace and evidence is required. Local checkpoints and claims are not tamper-proof.

Preview:

```powershell
python tooling/autonomy/operational.py resume C:/work/project C:/private/contract.json C:/private/run-002 --checkpoint C:/private/run-001/checkpoint.json --reason "Reviewed failure; grant one additional correction" --confirm-stopped --corrections 1 --seconds 900 --step 300
```

After explicit approval, repeat with --execute. Same contract bytes, project root and declared file hashes must match. Resume is a new authorized segment with a fresh budget (1–3 corrections), not a reset of total attempts/time. The first resumed developer invocation counts as a correction. The previous failure set is seeded to stop early if it repeats. A single-use claim prevents accidental replay; if startup fails after claiming, inspect the workspace and evidence rather than deleting the marker automatically. Prior logs and checkpoint remain; no auto-rollback, commit, merge or release. If criteria, scope, dependencies or policy must change, plan a new reviewed task and link its prior history manually. The M7 timeouts still apply only to direct subprocess waiting, not a hard process-tree or token limit. M8 adds optional usage accounting and observed token thresholds; see [metrics](METRICS.md). Cumulative elapsed time here excludes time between segments.

## Validation (no model calls)

```powershell
python -m unittest discover -s tooling/autonomy -p "test_*.py" -v
```

M7.1 tests use the original M7 controller, temporary workspaces, real synthetic subprocesses and a mocked Codex runner. They do not establish real CLI support, effective permissions, live model behavior or savings. See [workflow](../../workflows/operational-autonomy.md).

M10 adds an [experimental Claude adapter](CLAUDE-EXPERIMENTAL.md) in the trusted source checkout only. Codex remains the supported adoption priority; do not enable Codex usage metering for Claude.
