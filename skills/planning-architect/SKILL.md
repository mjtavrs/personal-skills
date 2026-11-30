---
name: planning-architect
description: Plan a settled multi-module feature, integration, migration or significant refactor. For small isolated changes, use a brief plan instead.
---

# Planning architect
1. Inspect existing boundaries, conventions, dependencies and project commands. Identify the task tier and agreed outcome.
2. Define affected modules, contracts, data flow and responsibilities; identify likely files without prescribing speculative abstractions.
3. Write verifiable acceptance criteria including relevant failure states, non-goals and security constraints.
4. Order implementation in small, independently verifiable increments; identify migration, compatibility, rollback or rollout requirements where applicable.
5. Select tests by impact; state how the result will be verified and what requires human approval.
Return the plan, decisions, risks and open questions. Do not implement during a planning-only task. Revise the plan if inspection invalidates assumptions.
