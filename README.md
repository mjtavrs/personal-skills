# Personal Skills

A modular, versioned toolkit for AI-assisted software engineering, with an emphasis on maintainability, evidence, cost control and developer learning.

## Status

**M1 — foundation for review.** The repository currently provides governance, a project instruction template, routing and a catalog of the ten existing skills. Agent adapters, installers, automated sandbox and benchmarks are planned, not implemented.

## Start here

- [AGENTS.md](AGENTS.md): rules for maintaining this toolkit.
- [Project AGENTS.md template](templates/AGENTS.md): starting point for a consuming project.
- [Engineering principles](core/principles.md), [quality gates](core/quality-gates.md) and [agent policy](core/agent-policy.md): shared contracts.
- [Skill catalog](skills/README.md): current skill paths and migration decisions.
- [Workflow routing](workflows/README.md): choose a workflow based on task risk.
- [Roadmap](ROADMAP.md) and [changelog](CHANGELOG.md): delivery status.

## Manual adoption (M1)

1. Review a specific commit of this repository and record its SHA in your project documentation.
2. Copy the project template to a new project's root AGENTS.md; if the file exists, reconcile the instructions manually rather than overwriting it.
3. Copy core/ to the project root, or adapt the template links to the actual location of the shared policies.
4. Select only relevant skills from the catalog. Before installation, review their content and consult the target tool's current skill format and discovery paths. Legacy names and metadata will be standardized in M2.
5. Record project-local commands, architecture, constraints and security boundaries in the project template. Keep sensitive context private.
6. Validate discovery and run a small task before adopting the toolkit more broadly.

No installer, agent runtime, model access, CI integration or Figma connection is provisioned by these instructions.

## Design

| Directory | Responsibility |
|---|---|
| core/ | Shared engineering and safety policies |
| skills/ | Portable skills (catalog now; migration in M2) |
| agents/ | Planned runtime-specific role definitions |
| workflows/ | Task routing and workflow recipes |
| profiles/ | Project-specific context guidance |
| templates/ | Reusable project instructions and artifacts |
| tooling/ | Planned deterministic automation |
| benchmarks/ | Planned cost and quality evaluation |

The ten legacy skill directories remain at the root until M2. The toolkit does not require paid services, but model usage and external tools may have their own limits or costs.
