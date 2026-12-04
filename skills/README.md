# Skill catalog

M7.1 expands the catalog to 18 portable instruction-only skills. Install only those relevant to your work; the canonical distribution directory is skills/, not a runtime discovery location.

| Skill | Primary trigger |
|---|---|
| [brainstorm-preflight](brainstorm-preflight/SKILL.md) | Explore ambiguous or consequential product and engineering decisions before implementation. Skip when requirements and approach are already settled. |
| [planning-architect](planning-architect/SKILL.md) | Plan a settled multi-module feature, integration, migration or significant refactor. For small isolated changes, use a brief plan instead. |
| [clean-code-editor](clean-code-editor/SKILL.md) | Improve maintainability in a scoped implementation or refactor, especially oversized components, mixed responsibilities, duplication and confusing names. Not a general review of an unrelated diff. |
| [domain-data-modeler](domain-data-modeler/SKILL.md) | Design or review entities, value objects, aggregates, domain invariants, state transitions, relational schemas and data migrations. Use when business rules or stored data shape changes. |
| [performance-optimization](performance-optimization/SKILL.md) | Investigate measured performance regressions, slow queries, excessive bundle size, resource usage or explicit latency budgets. Do not optimize without evidence. |
| [resilience-engineering](resilience-engineering/SKILL.md) | Design or review failure handling for unreliable networks, offline flows, dependency outages, retries, timeouts, duplicate delivery and recovery. |
| [secure-backend-review](secure-backend-review/SKILL.md) | Review technical security of changed endpoints, authentication, authorization, uploads, queries, integrations and trust boundaries. Exclude purely visual changes without security impact. |
| [privacy-compliance-review](privacy-compliance-review/SKILL.md) | Assess privacy and data-governance impact of changed personal-data collection, retention, access, logging, exports or third-party transfers. Not a general technical vulnerability review. |
| [ux-flow-critic](ux-flow-critic/SKILL.md) | Review user journeys, forms, navigation, dashboards and error recovery in a design or running application. Focus on usability, accessibility and feedback, not code structure. |
| [systematic-debugging](systematic-debugging/SKILL.md) | Investigate reproducible bugs, failing tests, intermittent errors and unexpected runtime behavior before changing code. Avoid speculative fixes. |
| [code-review](code-review/SKILL.md) | Review a proposed diff or pull request for correctness, regressions, maintainability, security-sensitive changes and missing tests. Review rather than edit unless explicitly requested. |
| [test-impact-analysis](test-impact-analysis/SKILL.md) | Select tests for a scoped change using changed files, callers, dependency impact, contracts and risk. Use to shorten iteration without removing required coverage. |
| [design-handoff](design-handoff/SKILL.md) | Prepare a bounded implementation handoff from approved Figma frames or other design references. Use before substantial UI implementation, not to redesign an approved interface. |
| [figma-to-code](figma-to-code/SKILL.md) | Implement an approved Figma or exported UI handoff within an existing codebase. |
| [sandbox-management](sandbox-management/SKILL.md) | Prepare or verify a disposable local environment before isolation-sensitive tests. |
| [exploratory-testing](exploratory-testing/SKILL.md) | Explore an approved running application through a bounded user persona. |
| [visual-regression](visual-regression/SKILL.md) | Detect unintended visual changes with reviewed browser baselines. |
| [task-contract](task-contract/SKILL.md) | Compile an approved task proposal against reviewed execution policy. |

## Migration from M1

| Previous path/name | Replacement |
|---|---|
| brainstorm-preflight / Brainstorming Preflight / brainstorming-preflight | brainstorm-preflight |
| clean-code-editor | clean-code-editor |
| componente-split-enforcer / component-split-enforcer | clean-code-editor |
| domain-data-modeler | domain-data-modeler |
| plain-language-explainer | Learning Mode in project instructions and core principles |
| planning-architect | planning-architect |
| resilience-performance-master | resilience-engineering and/or performance-optimization (as appropriate) |
| secure-backend-review | secure-backend-review |
| secure-compliance-reviewer | privacy-compliance-review; secure-backend-review for technical security |
| ux-flow-critic | ux-flow-critic |

The old root directories are removed from the new version, not erased from Git history. Projects pinned to M1 keep working at that revision. Update old references and remove obsolete installed copies only after reviewing a diff; do not install duplicate names. Keep project-local instructions and overrides.

## Authoring and evaluation

Follow the [Agent Skills specification](https://agentskills.io/specification), [Codex skill guidance](https://learn.chatgpt.com/docs/build-skills) and [Claude skill best practices](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices). These are references, not imported third-party skills. Use the minimal portable frontmatter (name and description), one clear scope, concise instructions, and explicit boundaries. Add supporting resources only when useful.

Run `node tooling/validators/validate-skills.mjs` and consult [routing cases](../benchmarks/skill-routing.md). Static validation does not establish model behavior or runtime compatibility. Record live results before claiming improvement.
