# Task classification and quality gates

Classify by the highest applicable risk, not the number of changed lines. Reclassify if scope changes. All tiers preserve unrelated work and require evidence appropriate to the change.

| Tier | Typical scope | Minimum gate |
|---|---|---|
| T0 — Trivial | Copy, isolated visual tweak, harmless documentation | Inspect diff; targeted verification; no mandatory delegation |
| T1 — Standard | Isolated bug or component with known behavior | Brief plan, acceptance check, targeted tests and relevant lint/type checks |
| T2 — Complex | Feature, integration, multi-module change, significant refactor | Written plan, acceptance criteria, affected dependencies and integration/E2E tests; independent review if available |
| T3 — Critical | Authentication, authorization, sensitive data, payments, destructive migrations, critical architecture or production operations | Explicit human approval for high-impact actions, risk analysis, independent technical review, relevant security and recovery checks, full applicable validation before release |

If uncertain between tiers, use the higher tier. Do not downgrade security-sensitive changes to fast path.

## Test selection

- When using a reviewed impact map, treat selector output as a plan, not evidence. Unknown dependencies, dirty state, changed map, unsupported changes and T3 broaden to full; invalid config blocks planning and requires manual full validation.
- During iteration run tests related to the change and its transitive impact. If impact cannot be established, broaden the scope.
- At task completion run applicable module/integration/visual checks, plus build/type/lint checks as appropriate.
- Before merge/release run the project's required CI and full applicable suite. Shared configuration, dependency, authentication and data migrations justify broader validation early.
- Browser exploration complements deterministic checks; it does not replace domain invariants, concurrency, security or recovery tests.
- Never remove, skip, weaken, rebaseline or alter expected results merely to obtain a passing run. Legitimate changes to acceptance criteria require explicit review.
- Report exact commands, exit status and failure details; distinguish not run, blocked, failed and passed.

## Design gate

For substantial UI work, identify approved frame/revision, component mappings, viewport and states (loading, empty, error, success) before implementation. If no design is approved, surface the gap and obtain approval for material choices. Verify accessibility and actual browser behavior; visual comparison with Figma is not the same as browser-to-browser regression. Baselines must be reviewed before adoption; compare matching browser context and never auto-update baselines or thresholds in verification. Missing or incompatible references are blocked. Use the project-local approved handoff packet with revision and hash-verified references; the toolkit validator checks structure and integrity, not authenticity of approval. For meaningful visual review, compare actual state and viewport, and report missing evidence.

## Definition of done

Acceptance criteria are satisfied with evidence; no unresolved blocking findings; required checks pass; any exceptions are explicitly accepted by a human without misrepresenting test status. Report limitations and follow-up work. A task may be implemented but not release-ready. The M7 ready_for_human_review status means configured local commands and review passed; required CI and human approvals remain separate. A blocked controller run is not a pass.
