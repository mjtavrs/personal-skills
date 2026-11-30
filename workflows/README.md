# Workflow routing

M1 defines the routing contract. Detailed recipes and automated orchestration are later milestones.

| Task | Default route |
|---|---|
| T0 | Inspect → edit → targeted check → report |
| T1 | Scope → brief plan → implement → targeted validation → report |
| T2 | Discovery → plan/criteria → implementation → affected tests → independent review when available |
| T3 | Risk/approval → plan/criteria → controlled implementation → security/recovery checks → independent review → release gate |

Add the design-to-code route for significant UI changes: approved design → bounded handoff → implementation → visual and functional review. Add sandbox exploration for meaningful user journeys when available; keep tests deterministic where possible. Use broader checks when the impacted surface is uncertain.

Apply [quality gates](../core/quality-gates.md) and [agent policy](../core/agent-policy.md). The presence of a workflow does not imply that supporting agents or automation are installed.
