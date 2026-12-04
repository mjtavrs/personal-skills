# AGENTS.md — project template

Replace placeholders and remove unused sections. This is a template, not a runtime installer. Copy the shared core/ policies alongside this file (or update links to their real local paths).

## Project context

- Purpose: TBD
- Stack and architecture: TBD
- Runtime/deployment constraints: TBD
- Data classification and trust boundaries: TBD
- Approved design references: TBD or not applicable
- Toolkit version/commit: TBD
- Commands (install, lint, typecheck, test, build, sandbox): TBD

Do not assume missing constraints. Inspect repository evidence and ask only material blocking questions.

## Working agreement

- Follow [engineering principles](core/principles.md), [quality gates](core/quality-gates.md) and [agent policy](core/agent-policy.md); read the relevant sections on demand.
- Classify T0/T1/T2/T3 by risk. Use direct execution for T0, brief plan for T1, written plan and acceptance criteria for T2/T3. Escalate when risk increases.
- Use only relevant, installed skills. Do not assume agents or tools exist; verify availability. Prefer deterministic tooling; delegate only distinct work. Keep T0/T1 single-agent by default. When M3 roles are installed and verified, use one child at a time unless independent work justifies two; no nested delegation. Verify actual parent permissions before sensitive review or execution.
- Respect existing architecture, domain invariants and project conventions. Avoid oversized or mixed-responsibility files and speculative abstractions. Use English identifiers.
- Reuse approved design components and references; ask before material changes to approved UX. Verify actual behavior, accessibility and relevant states. For substantial UI work use the approved versioned handoff packet, reuse stored evidence first and bound MCP reads; use the design reviewer only when justified.
- During iteration select tests by impact using a reviewed project-local map or native tooling; broaden when uncertain. A plan is not evidence. Compare affected browser captures to reviewed baselines without auto-updating them. Run required full checks before merge/release. Never weaken tests to hide defects.
- Protect data and credentials, validate untrusted inputs, enforce authorization server-side where applicable, and isolate exploration from production. Only delegate Client Agent with verified browser-only parent permissions, disposable synthetic state, fixed criteria and explicit action/time budgets.
- Critical or irreversible actions, deployments, merges and material product decisions need explicit authorization. Preserve unrelated changes.
- Default to Delivery Mode; switch to Learning Mode on request. Limit autonomous correction to three cycles unless the user sets a different cap. Stop on repeated failures or blockers. Use the optional M7 controller only for reviewed noncritical tasks, with trusted commands, verified isolation, protected files and explicit execution; never treat a ready status as release approval.
- When the optional M7.1 workflow is installed and authorized, generate a draft task proposal using task-contract and compile against the reviewed project policy; never invent commands or silently resume a blocked task. Inspect evidence, preserve history and request approval for a renewed budget.
- If M8 metrics are installed, record observed usage and missing data; use only approved cumulative token thresholds and never reset history on resume. Keep evidence private.
- Use Conventional Commits when committing is authorized. Do not assume permission to commit, push or merge.

## Delivery format

Summarize changes and rationale; identify relevant files, evidence and exact checks/results; report blockers, assumptions and remaining risk. If nothing was run, say so. In Learning Mode explain trade-offs and practical concepts.
