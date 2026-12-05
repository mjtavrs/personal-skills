# Personal Skills

A modular, versioned toolkit for AI-assisted software engineering, with an emphasis on maintainability, evidence, cost control and developer learning.

## Status

**M10 — Codex-first cross-platform distribution for review.** Governance, 18 portable skills, six optional Codex roles, design handoff, sandbox, deterministic testing and an opt-in correction controller, task compiler, checkpoint resume and Codex CLI adapter. M9 was merged and user reports tests passed. M10 adds read-only migration inventory, environment diagnostics and experimental Claude Code support. Real Codex CLI pilot, browser baselines and consumer CI trials remain pending.

## Start here

- [AGENTS.md](AGENTS.md): rules for maintaining this toolkit.
- [Project AGENTS.md template](templates/AGENTS.md): starting point for a consuming project.
- [Engineering principles](core/principles.md), [quality gates](core/quality-gates.md) and [agent policy](core/agent-policy.md): shared contracts.
- [Skill catalog](skills/README.md): current skill paths and migration decisions.
- [Codex agents](agents/codex/README.md): optional role definitions and installation.
- [Design-to-code workflow](workflows/design-to-code.md): approved packet, optional Figma MCP and visual review.
- [Sandbox and Client Agent](workflows/sandbox-client.md): disposable reference, personas, exploration and reports.
- [Intelligent testing](workflows/intelligent-testing.md): test impact, full gates and approved visual baselines.
- [Controlled autonomy](workflows/controlled-autonomy.md): bounded correction, protected criteria and human review.
- [Operational autonomy](workflows/operational-autonomy.md): generate, preview, execute and resume reviewed contracts.
- [Observability](tooling/autonomy/METRICS.md): usage, benchmark and advisory budgets.
- [Experimental Claude adapters](agents/claude/README.md): optional, live validation deferred.
- [Distribution CLI](tooling/distribution/README.md): pinned install, update, conflicts and doctor.
- [Workflow routing](workflows/README.md): choose a workflow based on task risk.
- [Roadmap](ROADMAP.md) and [changelog](CHANGELOG.md): delivery status.

## CLI adoption (M10)

Use [the distribution CLI](tooling/distribution/README.md) to install reviewed profiles and modules into a disposable consumer first. All mutations preview by default. No remote package is published; no runtime configuration is automatically authorized.

## Manual adoption (alternative)

1. Review a specific commit of this repository and record its SHA in your project documentation.
2. Copy the project template to a new project's root AGENTS.md; if the file exists, reconcile the instructions manually rather than overwriting it.
3. Copy core/ to the project root, or adapt the template links to the actual location of the shared policies.
4. Select only relevant skills from the catalog. For Codex, copy selected skill directories into the project's .agents/skills/ or the user-level ~/.agents/skills/; for Claude Code, the project's .claude/skills/ or the user-level ~/.claude/skills/. Review the migration table before replacing older copies; avoid duplicate skill names. Check current runtime documentation.
5. Record project-local commands, architecture, constraints and security boundaries in the project template. Keep sensitive context private.
6. Optionally install selected [Codex agent adapters](agents/codex/README.md); confirm named discovery, actual permissions and the baseline before delegating.
7. Validate discovery and run a small task before adopting the toolkit more broadly.

No agent runtime, model access, CI integration or Figma connection is provisioned by these instructions. See [operational setup](tooling/autonomy/OPERATIONAL.md), [controller setup](tooling/autonomy/README.md), [test tooling](tooling/testing/README.md) and [sandbox setup](tooling/sandbox/README.md) for opt-in local execution. For optional Figma setup see [profile](profiles/figma-mcp.md) and [pilot](benchmarks/design-to-code.md).

## Design

| Directory | Responsibility |
|---|---|
| core/ | Shared engineering and safety policies |
| skills/ | Canonical portable skills and migration catalog |
| agents/ | Six Codex role definitions; six experimental Claude adapters |
| workflows/ | Task routing and workflow recipes |
| profiles/ | Project-specific context guidance |
| templates/ | Reusable project instructions and artifacts |
| tooling/ | Static validators, sandbox, test selector, visual comparator and correction controller |
| benchmarks/ | Routing evaluation cases; live benchmarks planned |

M2 removes the legacy root paths; see the [migration catalog](skills/README.md). Run `node tooling/validators/validate-skills.mjs` (Node.js 18+) for the repository's static validation. [Routing evaluations](benchmarks/skill-routing.md) are designed but not yet executed in agent runtimes. The toolkit does not require paid services, but model usage and external tools may have their own limits or costs.
