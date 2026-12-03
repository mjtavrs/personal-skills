# Roadmap — v3.0

Each milestone requires evidence and review before being called complete. This roadmap is a proposal, not a commitment to dates.

| ID | Scope | Acceptance criteria | Status |
|---|---|---|---|
| M0 | Audit | Inventory and documented migration decisions | Initial audit complete |
| M1 | Core & governance | Root/project instructions, principles, task tiers, quality gates, agent policy, routing and preservation of existing skills | Merged |
| M2 | Skills refactoring | Curate and migrate ten legacy skills; add targeted skills; validate metadata and prepare routing evaluations; document compatibility limits | Merged; Windows validator passed; runtime trials pending |
| M3 | Agent foundation | Four Codex role adapters, static syntax, bounded delegation and baseline protocol; verify discovery and permissions in a real runtime | Merged; runtime trials pending |
| M4 | Design-to-code | Versioned handoff template, component mapping, optional MCP, implementation skill, review role and offline fixture; live pilot remains required | Merged; Windows fixture confirmed; live trial pending |
| M5 | Sandbox & client | Disposable reference app and Compose, synthetic data, personas, evidence and optional client role; verify actual browser-only permissions | Proposed for review; HTTP smoke passed; runtime isolation and browser trials pending |
| M6 | Intelligent testing | Impact-based checks, reviewed visual baselines, fallback to broad tests, full CI gate | Planned |
| M7 | Controlled autonomy | Bounded correction loop, failure escalation, independent review and immutable criteria | Planned |
| M8 | Metrics & benchmark | Compare baseline/design-first/agent-assisted runs with matched task criteria; record tokens where exposed, cost, time, quality and human interventions | Planned |
| M9 | Distribution & CLI | Version-pinned modular installation, dry-run/diff, no silent overwrite, Windows/macOS validation | Planned |
| M10 | Cross-platform support | Claude Code and other adapters validated separately; shared skills remain portable | Planned |

Collect a baseline before introducing new agents (M3–M5); M8 consolidates and evaluates those measurements. Prefer a small representative pilot and stop expanding automation that does not improve cost, time or quality.

M5 supplies a reference sandbox and manual client workflow, not a hardened agent runtime. Docker/MCP isolation, browser smoke, real Figma/Codex pilot and agent routing trials remain pending; regression selection and correction automation are later milestones.
