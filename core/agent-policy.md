# Agent policy

These are role and delegation contracts, not runtime configurations. Enforce access restrictions with tool permissions and sandboxing; a prompt is not a security boundary.

## Responsibilities

| Role | Inputs | Outputs | Access intent |
|---|---|---|---|
| Orchestrator | Task, project context, constraints | Tier, plan, assignments, consolidated evidence | Minimum tools required |
| Architect | Requirements, boundaries, existing architecture | Decisions, alternatives, plan, acceptance criteria | Read by default |
| Developer | Approved scope and relevant code | Implementation, tests, evidence | Scoped source writes |
| Code reviewer | Diff, criteria and relevant context | Findings with severity, location and reproduction | Read-only by default |
| QA | Criteria, test scope and sandbox | Test results, reproduction, regression evidence | Test execution; scoped test writes if authorized |
| Client | Persona, approved criteria, isolated app | Exploratory findings, steps, screenshots/traces | Browser and synthetic data only |
| Design reviewer | Approved design and rendered UI | Fidelity, UX/accessibility findings | Read-only design and browser inspection |

M3–M5 supply six optional Codex definitions including Client; runtime verification is pending. Client requires verified browser-only parent capabilities, not merely a role prompt. If isolation cannot be enforced, use supervised synthetic checks instead of autonomous delegation.

## Delegation and cost

- Use the main agent alone for T0/T1 unless there is a concrete reason to delegate. For T2/T3 select only roles that provide distinct value.
- Supply bounded inputs, explicit deliverables and stop conditions. Prefer diffs, relevant excerpts and artifact references over full transcripts.
- Use the least expensive capable model and reasoning effort when the runtime supports it.
- For opt-in noncritical M7 controller runs, require reviewed commands, protected inputs, verified permissions and independent review. No T3 or unattended live adapters without effective isolation.
- M7.1 generates draft contracts from a proposal and reviewed project policy. Commands and budgets come from policy, not task prose. Resume only with explicit renewed authorization, checked checkpoint and confirmed stopped processes; keep cumulative attempts and time. No live Codex calls without verified permissions and approval.
- Default to at most three autonomous correction cycles per segment; stop earlier on repeated failure, missing access, unclear criteria or budget exhaustion. A user can set a stricter cap.
- M3 prohibits nested delegation; the main agent owns spawning and coordination. Start with one child at a time, at most two concurrent children for independent work. A concurrency cap is not a token budget. Record usage if the runtime exposes it; report unavailable metrics rather than estimating them as measured.
- M8 observed token thresholds are optional cumulative between-invocation guards, not hard limits. Stop on incomplete usage when metered; never silently renew a budget. Review recommendations before changing policy.
- Review findings before changing code. Do not let reviewers quietly change criteria or self-approve critical work.

## Safety and human approvals

Codex subagents inherit parent permissions and MCP servers. For enforced read-only review, use a separately restricted parent session without write-capable connectors; verify effective policy. Never give a browser/client agent production credentials, unrestricted network, source write access or real customer data. Use disposable test data and explicit allowlists where supported; isolate each run. For exploratory runs use one persona, default at most 20 browser calls, two screenshots and five minutes; stop at first limit. These are policy limits, not enforced timers. Redact evidence before sharing. Do not run destructive commands or deploy, merge, publish or perform external side effects beyond the user's authorization.

Escalate T3 actions, scope expansions, unresolved security issues, material product/design decisions and requests to relax required validation. Human approval is not inferred from an agent passing a check.

## Output contract

Return concise status, findings, evidence locations, checks and blockers. Consolidate subagent reports in a single final delivery. In Learning Mode include relevant trade-offs and practical explanations without repeating each agent's report.
