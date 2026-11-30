# Personal Skills

A modular, versioned toolkit for AI-assisted software engineering, with an emphasis on maintainability, evidence, cost control and developer learning.

## Status

**M3 — agent foundation for review.** The repository provides governance, 13 portable skills and four opt-in Codex agent definitions. Runtime discovery, isolation and delegation trials are pending. Installers, automated sandbox and live benchmarks remain planned.

## Start here

- [AGENTS.md](AGENTS.md): rules for maintaining this toolkit.
- [Project AGENTS.md template](templates/AGENTS.md): starting point for a consuming project.
- [Engineering principles](core/principles.md), [quality gates](core/quality-gates.md) and [agent policy](core/agent-policy.md): shared contracts.
- [Skill catalog](skills/README.md): current skill paths and migration decisions.
- [Codex agents](agents/codex/README.md): optional role definitions and installation.
- [Workflow routing](workflows/README.md): choose a workflow based on task risk.
- [Roadmap](ROADMAP.md) and [changelog](CHANGELOG.md): delivery status.

## Manual adoption (M3)

1. Review a specific commit of this repository and record its SHA in your project documentation.
2. Copy the project template to a new project's root AGENTS.md; if the file exists, reconcile the instructions manually rather than overwriting it.
3. Copy core/ to the project root, or adapt the template links to the actual location of the shared policies.
4. Select only relevant skills from the catalog. For Codex, copy selected skill directories into the project's .agents/skills/ or the user-level ~/.agents/skills/; for Claude Code, the project's .claude/skills/ or the user-level ~/.claude/skills/. Review the migration table before replacing older copies; avoid duplicate skill names. Check current runtime documentation.
5. Record project-local commands, architecture, constraints and security boundaries in the project template. Keep sensitive context private.
6. Optionally install selected [Codex agent adapters](agents/codex/README.md); confirm named discovery, actual permissions and the baseline before delegating.
7. Validate discovery and run a small task before adopting the toolkit more broadly.

No installer, agent runtime, model access, CI integration or Figma connection is provisioned by these instructions.

## Design

| Directory | Responsibility |
|---|---|
| core/ | Shared engineering and safety policies |
| skills/ | Canonical portable skills and migration catalog |
| agents/ | Four Codex role definitions; other adapters planned |
| workflows/ | Task routing and workflow recipes |
| profiles/ | Project-specific context guidance |
| templates/ | Reusable project instructions and artifacts |
| tooling/ | Static skill and agent validators; broader automation planned |
| benchmarks/ | Routing evaluation cases; live benchmarks planned |

M2 removes the legacy root paths; see the [migration catalog](skills/README.md). Run `node tooling/validators/validate-skills.mjs` (Node.js 18+) for the repository's static validation. [Routing evaluations](benchmarks/skill-routing.md) are designed but not yet executed in agent runtimes. The toolkit does not require paid services, but model usage and external tools may have their own limits or costs.
