---
name: code-review
description: Review a proposed diff or pull request for correctness, regressions, maintainability, security-sensitive changes and missing tests. Review rather than edit unless explicitly requested.
---

# Code review
- Read the acceptance criteria, diff and relevant context; inspect callers and changed contracts when needed. Prioritize newly introduced or materially affected problems.
- Look for wrong behavior, boundary cases, data integrity, authorization, concurrency, compatibility and missing meaningful tests. Apply specialized security or performance review only when justified.
- Distinguish verified findings, plausible risks and style preferences. Avoid speculative or unrelated cleanup requests.
- For each actionable finding provide severity (blocking/high/medium/low), file/line, failing scenario or evidence, impact and suggested correction.
- State checks actually run and gaps; explicitly say when no actionable findings were found. Do not self-approve a critical change or treat a passing test suite as proof of absence of bugs.
Return findings first. Do not modify implementation, acceptance criteria or baselines during a review-only task.
