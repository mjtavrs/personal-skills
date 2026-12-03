---
name: exploratory-testing
description: Explore an approved running application through a bounded user persona and produce reproducible findings. Use after implementation and sandbox verification, not as a substitute for deterministic tests.
---

# Exploratory testing
- Receive fixed criteria, persona, permitted URL, synthetic data, revision, viewport, budget and verified permissions. Stop if any essential input or isolation is missing.
- Work through the UI like that persona. Start with accessibility snapshots and ordinary browser actions; cover a happy path, relevant invalid input, recovery, empty/loading/error states and keyboard/mobile behavior as applicable.
- Observe actual feedback and compare against criteria. Record pass, fail, blocked or not-run separately; no invented actions or findings. Avoid arbitrary JS, file access, real accounts, external URLs or modifying application code.
- Default to one persona, 20 browser tool calls, two screenshots and five minutes wall time per exploratory run; these are policy limits, not runtime enforcement. Stop at the first reached limit or unsafe condition. Request approval for expansion.
- Capture only evidence needed to reproduce findings. Prefer short snapshots, filtered logs and a screenshot at a failure. Video/trace on demand via authorized deterministic tooling; do not send entire media by default.
Return criteria outcomes and findings with severity, steps, expected/actual and evidence paths using the client report template. The developer fixes defects; QA runs regression tests. Never weaken acceptance criteria or claim comprehensive coverage.
