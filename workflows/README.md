# Workflow routing

M3–M5 add optional Codex role definitions; the main agent remains the orchestrator. M7–M7.1 add opt-in local correction orchestration and checkpoint-aware task compilation via reviewed commands.

| Task | Default route |
|---|---|
| T0 | Inspect → edit → targeted check → report |
| T1 | Scope → brief plan → implement → targeted validation → report |
| T2 | Discovery → plan/criteria → implementation → affected tests → independent review when available |
| T3 | Risk/approval → plan/criteria → controlled implementation → security/recovery checks → independent review → release gate |

Use the [design-to-code workflow](design-to-code.md) for significant UI changes: approved design → bounded handoff → implementation → visual and functional review. Use the [sandbox and client workflow](sandbox-client.md) for meaningful user journeys only when effective isolation is verified; keep tests deterministic where possible. Use the [intelligent testing workflow](intelligent-testing.md) for impact planning, browser regression and full gates. Use broader checks when the impacted surface is uncertain. Use [controlled autonomy](controlled-autonomy.md) only for bounded noncritical tasks with verified permissions and explicit opt-in. Prefer [operational autonomy](operational-autonomy.md) for contract generation and explicit checkpoint resume.

For T2/T3, delegate an architect only if planning needs separate expertise, a developer only for a bounded work package, a reviewer for independent findings, and QA when validation scope warrants it. Prefer the main agent for routine implementation and deterministic test runs. Delegate design-reviewer only for meaningful visual uncertainty after implementation. Delegate Client only with verified browser-only parent capabilities and a bounded persona. Do not spawn all roles automatically. See [Codex adapters](../agents/codex/README.md).

Use [observability](../tooling/autonomy/METRICS.md) for measured usage and matched benchmark comparisons; advisory budgets do not override approved policy.

Apply [quality gates](../core/quality-gates.md) and [agent policy](../core/agent-policy.md). The presence of a workflow does not imply that supporting agents or automation are installed.
