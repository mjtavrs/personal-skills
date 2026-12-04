# Skill routing evaluation — M7.1

These are 54 proposed evaluation prompts (two positive and one negative per skill), not results of live agent runs. Negative means the named skill should not activate for that prompt alone; other skills may be appropriate. Use fresh sessions and the same installed catalog, model, reasoning settings and task context. Test implicit routing without naming the skill; separately test explicit invocation and discovery. Record actual loaded skills, correctness, unnecessary activations, token usage if exposed and evidence. Do not infer quality from routing alone.

| Skill | Positive A | Positive B | Negative |
|---|---|---|---|
| brainstorm-preflight | Choose between offline sync and online-only workflow | Unclear feature goal with two conflicting stakeholder constraints | Implement an already approved one-line label |
| planning-architect | Plan a multi-module feature with API changes | Plan a reversible schema migration | Fix a typo |
| clean-code-editor | Refactor a 650-line UI component with mixed I/O and rendering | Remove duplication without changing behavior | Review an unrelated PR without editing |
| domain-data-modeler | Model order state transitions and invariants | Change a unique constraint with existing records | Change a dashboard color |
| performance-optimization | Investigate a measured slow query | Profile a bundle-size regression against a baseline | Invent an optimization without evidence |
| resilience-engineering | Design offline write reconciliation | Handle duplicate delivery and partial failure | Rename a local variable |
| secure-backend-review | Review tenant-scoped authorization | Review an upload endpoint and input validation | Adjust static typography |
| privacy-compliance-review | Add export of personal records | Review retention and sensitive logs | Fix an algorithm over non-personal data |
| ux-flow-critic | Review onboarding failure recovery | Inspect keyboard focus and form errors | Review SQL indexes |
| systematic-debugging | Investigate intermittent failing checkout tests | Reproduce a runtime crash before fixing | Implement a clearly specified new feature |
| code-review | Review a PR diff for regressions | Inspect a changed contract and callers | Implement a new component without asking for review |
| test-impact-analysis | Select checks after shared configuration changes | Select checks after a component change | Explain what a variable means |
| design-handoff | Prepare approved Figma frames for React implementation | Map approved mockup states to existing components | Choose a new visual identity from scratch |
| figma-to-code | Implement an approved mobile packet in an existing React app | Implement an approved exported design with no MCP access | Review an existing screen without implementation |
| sandbox-management | Verify disposable network and synthetic seed before exploration | Prepare a local isolated fixture for integration tests | Correct a typo |
| exploratory-testing | Explore an approved flow with a manager persona | Investigate mobile feedback through a verified sandbox | Run existing unit tests only |
| visual-regression | Compare approved browser baseline against changed dashboard | Investigate visual diff after CSS change | Create an initial Figma design |
| task-contract | Prepare an authorized bounded controller task | Compile a proposal against reviewed project policy | Fix a typo directly |

## Result template

Record runtime/version, model, catalog commit, case, expected/actual activation, pass/fail, evidence and usage where available. Repeat when routing is ambiguous. Compare against the M1 baseline where possible. Runtime trials remain pending.
