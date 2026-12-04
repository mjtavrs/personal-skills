# Observability and benchmark — M8

Python 3.11+, standard library only. The collector reads private M7.1 checkpoints and Codex JSONL logs; it does not call a model or execute recorded commands.

## Collect

```powershell
python tooling/autonomy/metrics.py collect C:/private/evidence C:/private/evidence/run-002/checkpoint.json
```

Pass the common evidence root and latest checkpoint. Preserve previous checkpoints and logs in their original locations. The collector verifies predecessor SHA-256, lineage and cumulative attempt/time counters. It counts fresh single-turn streams with one thread.started, turn.started and turn.completed event, valid usage and no errors. Duplicate threads, missing logs or unsuccessful adapters make totals incomplete. Optional fields remain null when absent. Input plus output is the total; cached input and reasoning output are subsets, not additional tokens. Verify these semantics against the installed runtime before using real measurements.

Scope is controller developer/reviewer Codex adapters only: orchestrator, interactive sessions, separate MCP/model calls and other providers are excluded. Active seconds exclude time between segments. Logs/checkpoints are operator-owned evidence, not tamper-proof billing records.

Optional estimate: copy the pricing template, supply a verified single model's current USD per-million-token rates and date, then add --pricing C:/private/pricing.json. Only use if every included invocation uses that model and matching pricing semantics. Missing cached usage or unsupported cache-write charges make cost unknown. Explicit assumeNoCacheWrites is an operator assumption. Estimates are API-equivalent, not subscription charges or account quota.

## Observed budget

Add --max-observed-tokens 100000 to the M7.1 run preview, then authorize with --execute only after review. The number is illustrative, not a recommended budget. The controller checks accumulated complete usage before each developer/reviewer invocation and stops before another call when the threshold is reached. Missing usage blocks further model calls. The last invocation can overshoot; a final successful review may still return ready_for_human_review with observedBudgetReached=true. This is not a hard model token limit, a cost cap or a quota guarantee.

Resume inherits the threshold unless explicitly replaced by a new cumulative threshold. It does not reset past tokens. With metering enabled, keep all segment directories under the new output's parent. A renewed budget requires human approval, matching checkpoint and confirmed stopped processes. Deterministic checks are not metered model calls. Keep logs private and verify actual isolation as in [operational setup](OPERATIONAL.md).

## Compare

```powershell
python tooling/autonomy/metrics.py compare C:/private/benchmark.json
```

Copy the benchmark template. Include all attempts, including failures, once per run ID. Match case, contextKey (fixed revision, criteria, environment, model/effort, pricing and measurement conditions), usageScope and tier. A is baseline; B/C are alternative workflows. Record accepted only after independent human review; never derive it from controller readiness alone. Use null for unavailable metrics. Human interventions, wall time and missed defects require independent recording. Cost/tokens per accepted divide all runs' consumption by accepted count; missing values suppress that statistic. Compare output contains reductions relative to matched A; negative means increase.

Recommendations require at least five accepted runs, at least 80% acceptance and complete accepted active time/correction/token fields. Use nearest-rank p90 with 25% time/token headroom, capped at controller limits for time and corrections. These are preliminary advisory defaults, not statistical proof or automatic policy edits. Review defects, sample bias, failures and platform variance before adopting; token scope must match the proposed budget.

## Checks

```powershell
python -m unittest discover -s tooling/autonomy -p "test_*.py" -v
```

14 new synthetic tests cover collection, pricing, comparisons and controller budget integration. No live Codex calls or actual savings were measured. See [benchmark protocol](../../benchmarks/observability.md).
