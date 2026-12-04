# Controlled autonomy — M7

For M7.1 contract generation, Codex CLI adapter and explicit checkpoint resume, see [operational autonomy](operational-autonomy.md).

Default to direct execution for trivial/routine work. Use this opt-in controller for bounded noncritical tasks with an approved scope, real permissions and clear acceptance criteria. T3 uses the manual critical workflow.

1. Human/orchestrator reviews acceptance criteria, source scope, protected paths (including tests, baselines, maps and adapters), all required checks and independent reviewer. Prepare disposable environment using M5 policy. Preview the [task template](../templates/autonomy-task.json).
2. Choose iteration checks from the M6 impact plan; broaden on uncertainty. Supply the entire required local check set. Do not treat plan output as test evidence.
3. Explicitly execute the [controller](../tooling/autonomy/README.md). Developer implements within scope; targeted checks run. If successful, run all configured checks, then independent review. A failed check or review yields stable IDs and private evidence references for the next correction.
4. Stop on repeated failure set, correction cap, timeout, malformed or blocked adapter/check, protected file change or boundary violation. Do not weaken criteria or retry a blocked run automatically. Inspect evidence and ask for human direction. Changes may remain in the disposable workspace.
5. A ready_for_human_review result allows human review, not deployment. Run all required project CI, platform and security gates separately. Human approves any intentional baseline/criteria change, commits and merge according to project policy.

The controller does not spawn named Codex subagents by itself. Separate reviewed commands implement the adapter contract; use appropriate role definitions and verified runtime capabilities. Process and file guards are not security isolation; token accounting and evaluation follow in M8.
