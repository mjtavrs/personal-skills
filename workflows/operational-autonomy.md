# Operational autonomy — M7.1

1. Use the main Codex session as orchestrator. Apply the task-contract skill for an explicitly requested, bounded T1/T2 controlled task. Inspect existing project files and approved criteria, then write a private task proposal. No model call is needed for compilation.
2. Use a human-reviewed project policy with complete check set, adapters, fixed protected files and budget limits. Policy is configured per project, not re-created by the model per task. The proposal cannot supply commands or budget values.
3. Generate a draft contract and preview it. Verify actual sandbox restrictions, all declared paths, test impact and independent review; then explicitly authorize execution. Use full iteration checks if the selected IDs or impact cannot be justified. T0 direct; T3 manual.
4. Run the [operational controller](../tooling/autonomy/OPERATIONAL.md). Keep private checkpoints and structured evidence. The adapter starts fresh Codex CLI sessions for developer/reviewer; it does not spawn a named TOML subagent or resume an internal model conversation.
5. On blocked status, inspect evidence and workspace. Only eligible operational interruptions with unchanged protected inputs and matching declared file hashes may resume. Confirm descendants stopped, provide reason and renewed budget, and authorize explicitly. Do not silently restart, discard the history, or bypass integrity failures.
6. Ready for human review is not release approval. Run independent required CI and obtain human review.

M8 consumes the cumulative counters and raw CLI event files when trustworthy usage data is available. M9 packages project templates and installation; it must not auto-authorize execution. See [M7 policy](controlled-autonomy.md).
