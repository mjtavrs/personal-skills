# Roadmap — v3.0

Each milestone requires evidence and review before being called complete. This roadmap is a proposal, not a commitment to dates.

| ID | Scope | Acceptance criteria | Status |
|---|---|---|---|
| M0 | Audit | Inventory and documented migration decisions | Initial audit complete |
| M1 | Core & governance | Root/project instructions, principles, task tiers, quality gates, agent policy, routing and preservation of existing skills | Merged |
| M2 | Skills refactoring | Curate and migrate ten legacy skills; add targeted skills; validate metadata and prepare routing evaluations; document compatibility limits | Merged; Windows validator passed; runtime trials pending |
| M3 | Agent foundation | Four Codex role adapters, static syntax, bounded delegation and baseline protocol; verify discovery and permissions in a real runtime | Merged; runtime trials pending |
| M4 | Design-to-code | Versioned handoff template, component mapping, optional MCP, implementation skill, review role and offline fixture; live pilot remains required | Merged; Windows fixture confirmed; live trial pending |
| M5 | Sandbox & client | Disposable reference app and Compose, synthetic data, personas, evidence and optional client role; verify actual browser-only permissions | Merged; user reports tested/approved; detailed runtime evidence not supplied |
| M6 | Intelligent testing | Deterministic impact plan, full fallback, reviewed baseline comparator, self-checks; real consumer visual/CI trial required | Merged; Windows tests passed (user report); live consumer trials pending |
| M7 | Controlled autonomy | Opt-in command controller, correction bounds, failure escalation, protected-input hashes, review and evidence; live adapter pilot required | Merged; tests passed (user report); live adapters pending |
| M7.1 | Operational autonomy | Contract compiler, Codex adapter, checkpoint resume and complexity budgets; real CLI pilot required | Merged; user reports tests passed; real CLI pilot pending |
| M8 | Metrics & benchmark | Compare matched workflows, account for measured tokens/cost/time/quality across segments; advisory budgets and between-invocation token controls | Merged; user reports tests passed; live benchmark pending |
| M9 | Distribution & CLI | Version-pinned modular installation, dry-run/diff, lock and conflict detection; Windows/macOS validation | Merged; user reports tests passed; runtime pilots pending |
| M10 | Codex-first cross-platform support | Read-only migration audit, platform diagnostics, pinned distribution matrix, Windows/macOS pilot | Proposed for review; matrix and live Codex pilot pending |
| Post-M10 | Experimental Claude Code | Actual runtime, permissions and usage accounting | Deferred until adoption |

Collect a baseline before introducing new agents (M3–M5); M8 consolidates and evaluates those measurements. Prefer a small representative pilot and stop expanding automation that does not improve cost, time or quality.

M7.1 supplies an opt-in compiler, resume controller and Codex CLI adapter, not a security sandbox, process-tree limit, hard token budget or verified live Codex integration. Live consumer visual baseline, CI and adapter trials remain outstanding.

M8 adds local metrics, comparison and advisory budget recommendations, not a hard token limit or verified savings. Real CLI usage and matched benchmark pilots remain required.

Codex is the primary runtime. Claude Code support is experimental and does not block Codex adoption. M10 code review and CI are separate from live runtime acceptance.
