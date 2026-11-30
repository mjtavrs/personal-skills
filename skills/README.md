# Skill catalog — transition inventory

Existing skills are preserved in their original root directories during M1. These links are inventory references, not install-ready discovery paths. M2 will standardize metadata, naming, triggers and output contracts before moving skills into this directory.

| Existing skill | M2 proposal |
|---|---|
| [brainstorm-preflight](../brainstorm-preflight/SKILL.md) | Normalize identifier; ask only material questions; generalize environment |
| [clean-code-editor](../clean-code-editor/SKILL.md) | Retain; avoid unrelated cleanup and repeated reports |
| [componente-split-enforcer](../componente-split-enforcer/SKILL.md) | Fix directory typo; use cohesion rather than hard line-count targets |
| [domain-data-modeler](../domain-data-modeler/SKILL.md) | Add invariants, domain boundaries and safe migration guidance |
| [plain-language-explainer](../plain-language-explainer/SKILL.md) | Activate for Learning Mode or stakeholder communication |
| [planning-architect](../planning-architect/SKILL.md) | Add acceptance criteria, verification and rollback planning |
| [resilience-performance-master](../resilience-performance-master/SKILL.md) | Split into resilience and measurement-led performance guidance |
| [secure-backend-review](../secure-backend-review/SKILL.md) | Retain; clarify scope and evidence |
| [secure-compliance-reviewer](../secure-compliance-reviewer/SKILL.md) | Separate privacy/compliance from technical security checks |
| [ux-flow-critic](../ux-flow-critic/SKILL.md) | Expand with approved design references, accessible flows and states |

## Contribution contract

Use a lowercase kebab-case identifier matching the folder, concise trigger-oriented description, clear exclusions, bounded workflow, concrete verification and compact outputs. Keep tool-specific configuration outside portable skill instructions where possible. Include scripts/references only when justified and test discovery on supported runtimes before claiming compatibility.

Do not activate multiple skills for overlapping responsibilities without a specific reason.
