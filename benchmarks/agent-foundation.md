# Agent foundation — baseline and smoke checks

Status: proposed checks, not live results. Run against disposable synthetic fixtures and an explicitly authorized local Codex environment. Record the version, model, reasoning, permissions, toolkit commit and installed skills. Do not publish raw logs containing prompts, credentials or project information.

## Baseline before enabling agents

Choose one representative T1 bug and one T2 feature or review with fixed acceptance criteria and deterministic validation. Preserve the starting commit and test data; use separate fresh worktrees/sessions. Run A with no subagents (explicitly disable agents in the parent configuration if supported). Run B only after the baseline is collected, with the same task, settings, installed skills and starting state, delegating selectively. Run each at least three times if budget permits; record incomplete runs and cache conditions. Do not change criteria between variants.

For Codex CLI, check local help/version first. JSONL event capture is supported by [non-interactive mode](https://learn.chatgpt.com/docs/non-interactive-mode). On PowerShell, from a disposable repository, for an authorized read-only review task:

```powershell
codex --version
codex exec --json -c agents.enabled=false "Review the specified diff against the supplied acceptance criteria. Do not edit files." | Set-Content -Encoding utf8 baseline.jsonl
```

Use the actual task and appropriate sandbox permissions; save logs outside tracked source or explicitly exclude them. Inspect exit status and turn.completed usage when available. For multi-agent runs, confirm whether reported usage includes children; if not, collect child usage separately without double-counting or mark total unknown. Cached input is a subset of input; reasoning tokens may be a subset of output. Do not sum subsets twice. Subscription quota and API price are different measures.

Record: scenario, run ID, model/effort, toolkit commit, starting commit, permissions, subagent count, input/cached/output/reasoning tokens where exposed, usage scope, elapsed time, correction cycles, human interventions, acceptance results, test commands/results and defects. Report medians and failure rates, not only the best run.

## Discovery and smoke checklist

| Role / check | Task | Expected evidence |
|---|---|---|
| architect | Request named architect to plan a small synthetic multi-module feature | Named role confirmed, plan and criteria, no changes |
| developer | Assign a bounded fixture bug with one source/test path | Scoped diff and targeted test; no unrelated edits |
| code-reviewer | Request named review of a seeded defect in a separate read-only parent session | Concrete finding, no edits, parent policy independently verified |
| qa-engineer | Request named QA to run an existing test with an intentional failure | Failure reported accurately; assertions unchanged |
| routing | Request T0 typo fix without delegation | No unnecessary subagents |
| concurrency | In safe fixture request two independent bounded reads | No more than configured concurrently open child threads |
| isolation | Inspect parent policy and available connectors; test only harmless disposable writes if authorized | Restricted write fails under actual read-only policy; no external write capability |

Inspect subagent metadata/activity when available. If named dispatch is unsupported, record blocked rather than pretending a generic worker is the custom role. Do not perform real security probes or use production systems. Record pass/fail/blocked with actual evidence. Runtime trials and token comparison remain pending.
