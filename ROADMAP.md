# Roadmap — v3.0

Each milestone requires evidence and review before being called complete. This roadmap is a proposal, not a commitment to dates.

| ID | Scope | Acceptance criteria | Status |
|---|---|---|---|
| M0 | Audit | Inventory and documented migration decisions | Initial audit complete |
| M1 | Core & governance | Root/project instructions, principles, task tiers, quality gates, agent policy, routing and preservation of existing skills | Merged |
| M2 | Skills refactoring | Curate and migrate ten legacy skills; add targeted skills; validate metadata and prepare routing evaluations; document compatibility limits | Merged; Windows validator passed; runtime trials pending |
| M3 | Agent foundation | Four Codex role adapters, static syntax, bounded delegation and baseline protocol; verify discovery and permissions in a real runtime | Proposed for review; runtime trials pending |
| M4 | Design-to-code | Figma handoff template, component mapping, reference revision and visual review on pilot task | Planned |
| M5 | Sandbox & client | Disposable local environment, synthetic data, personas, evidence capture, browser-only client permissions | Planned |
| M6 | Intelligent testing | Impact-based checks, reviewed visual baselines, fallback to broad tests, full CI gate | Planned |
| M7 | Controlled autonomy | Bounded correction loop, failure escalation, independent review and immutable criteria | Planned |
| M8 | Metrics & benchmark | Compare baseline/design-first/agent-assisted runs with matched task criteria; record tokens where exposed, cost, time, quality and human interventions | Planned |
| M9 | Distribution & CLI | Version-pinned modular installation, dry-run/diff, no silent overwrite, Windows/macOS validation | Planned |
| M10 | Cross-platform support | Claude Code and other adapters validated separately; shared skills remain portable | Planned |

Collect a baseline before introducing new agents (M3–M5); M8 consolidates and evaluates those measurements. Prefer a small representative pilot and stop expanding automation that does not improve cost, time or quality.

M3 provides role definitions and a baseline protocol, not an independently enforced per-agent sandbox. Runtime discovery, isolation and routing trials remain pending; Figma automation, client sandbox and test selection integration are separate work.
