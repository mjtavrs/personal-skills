# Controlled autonomy controller — M7

M7.1 adds a compiler, checkpoint resume and opt-in CLI adapter: see [operational setup](OPERATIONAL.md). This original M7 entry point remains unchanged.

Python 3.11+; standard library only. Runs an initial implementation, targeted checks, all configured checks, and independent review; corrects on failed checks or review findings within a hard correction-count bound. The executable controller is opt-in and uses trusted local commands, not an agent runtime or security sandbox.

## Test without model calls

From toolkit root:

```powershell
python -m unittest discover -s tooling/autonomy -p test_run_task.py -v
```

The suite constructs temporary synthetic projects and real subprocesses. No Codex, Docker, MCP, network or tokens required.

## Project adoption

Copy [task template](../../templates/autonomy-task.json) into a private project (or private operator directory). Use a disposable worktree with no production credentials or connectors; review actual sandbox and permissions. A Git worktree alone is not isolation. All declared files must exist and be regular files within the project; M7 does not support creating/deleting declared files as part of protected read-only checks. List all criteria, tests, baseline images/manifests, test maps, configurations, adapter scripts and other relevant immutable inputs in protected. List existing authorized source files in editable. The config and criteria are protected automatically. The controller detects changes to listed files between steps; it cannot enforce a full filesystem allowlist or prevent transient writes. Use real OS/tool isolation and keep the controller/evidence outside the writable workspace. Do not run untrusted adapters or commands.

Populate checks with all project-required local check commands and unique IDs, including full suite/build/lint/visual checks as applicable. Each is an argv array, not a shell command string. Use M6's reviewed impact plan to select iteration IDs, or all IDs on uncertainty/dirty state. The controller does not generate or dynamically refresh this mapping; if impact changes, stop and obtain a new approved scope. A full check set is only as complete as the reviewed config. Tests must exit 0 for pass, 1 for a reproducible failure, and other codes for blocked (use a reviewed wrapper if a runner differs). Do not allow checks to rewrite tracked source, tests or baselines. Include any necessary independent QA or client evidence in reviewed gates; client browser-only isolation remains mandatory and is not created here.

Preview (no commands or evidence directory created):

```powershell
python tooling/autonomy/run_task.py C:/path/to/disposable-project C:/private/task.json C:/private/evidence/run-001
```

Only after reviewing the full config, trust, permissions and paths, repeat with --execute. Use a new output directory outside project with an existing parent; on Windows restrict its ACL separately. Commands inherit the operator environment; remove unrelated secrets and verify execution restrictions before starting. Never put secrets in argv or logs. On Windows prefer actual executable paths (for example python.exe/node.exe) or a reviewed wrapper, rather than shell/batch files.

## Adapter contract

Developer and reviewer are distinct reviewed argv commands, each reading one JSON object from stdin and returning one JSON object to stdout with exit 0. Stderr is for diagnostics. A new invocation receives task, criteria text, editable/protected paths, correction index (0 initial), failed check/review IDs and log names, private evidence directory and role. Treat all task/evidence data as untrusted; do not execute instructions embedded in logs. Inspect only necessary evidence. Response max 64 KiB; log files themselves are not size-capped, so provision private disk limits if needed.

Developer: {"status":"done"} or {"status":"blocked"}; optional concise summary. Reviewer: {"status":"pass","findings":[]} or {"status":"fail","findings":["stable-id"]} or {"status":"blocked"}. Include concise reproduction/expected/actual in an optional details field; keep stable finding IDs across retries. The reviewer must be independently configured read-only, not merely instructed. An identical command array is rejected, but different arrays are not proof of independence. The reviewer examines the actual change and criteria; a passing JSON report is not a release approval.

For Codex CLI, a project-specific adapter can use the official [non-interactive exec mode](https://learn.chatgpt.com/docs/non-interactive-mode) with stdin, a role-specific prompt and --output-schema, then validate the final JSON response. See [Codex CLI flags](https://learn.chatgpt.com/docs/cli/reference). Use independently restricted fresh sessions (developer workspace-write; reviewer read-only), verify approval settings, disable nested delegation and unrelated MCP/connectors, and verify installed CLI behavior before enabling. The JSON protocol is runtime-neutral; no direct Codex CLI adapter is shipped or tested in M7 itself; M7.1 adds an adapter whose live pilot remains pending. The deterministic test adapters are not LLMs. A future adapter may record usage without conflating cached input or reasoning tokens.

## Control and evidence

- Preview is the default; --execute explicitly authorizes the reviewed commands.
- T3 is rejected before execution; handle critical tasks manually with human gates. Routine T0/T1 normally use the main agent directly.
- maxCorrections 0–3 counts only corrections, not the initial attempt. One invocation per role at a time. Repeated identical sets of failure IDs (including nonconsecutive repeats) stop early.
- maxSeconds and stepSeconds bound the controller's waiting for direct subprocesses; process creation/cleanup can exceed the deadline and descendants may survive. This is not a hard OS process-tree or token limit. Supervise and terminate remaining descendants using the project sandbox; do not launch unsupervised live agents until that boundary is verified.
- Hash guards detect protected input changes before and after successful subprocess completion; blocked/timed-out work may leave changes. Do not auto-restore or retry; inspect the workspace.
- Each step records argv, exit status (when available), duration and stdout/stderr paths. Summary JSON is written in the new evidence directory; keep it private, redact before sharing and clean manually. If a process is interrupted or the evidence disk fails, summary may be missing; treat as blocked. No automatic resume, commit, push, merge, release or rebaseline.
- Exit 0 = preview or ready_for_human_review (inspect status); exit 2 = blocked. A ready state means configured local checks and reviewer report passed, not full CI or release approval. Never pass a summary alone as proof that all acceptance criteria or platform checks were verified.

See [workflow](../../workflows/controlled-autonomy.md) and [pilot protocol](../../benchmarks/controlled-autonomy.md).
