---
name: test-impact-analysis
description: Select tests for a scoped change using changed files, callers, dependency impact, contracts and risk. Use to shorten iteration without removing required coverage.
---

# Test impact analysis
1. Inspect the diff and project test configuration. Map changed behavior to direct tests, callers, transitive dependents, shared fixtures and external contracts.
2. Choose relevant unit, integration, E2E, visual and security checks based on risk. For schema/auth/shared configuration/dependency changes or uncertain impact, broaden early.
3. Use existing deterministic selectors, tags or dependency-aware tooling only after verifying their semantics. A changed-file selector may miss dynamic or cross-service dependencies. If the toolkit selector and a reviewed project map are present, use them for clean committed iteration diffs. Unknown/deleted paths, changed map, dirty state, missing evidence and T3 broaden; invalid config blocks planning. Its output is not test execution.
4. Run targeted checks during iteration; run required broader/full applicable CI before merge or release as specified by the project. Do not silently skip required checks.
5. Record selection rationale, exact commands, exit status and gaps. Report no selected tests as a gap, not success. Never delete or weaken tests to save cost.
Return test scope, evidence and remaining required gates.
