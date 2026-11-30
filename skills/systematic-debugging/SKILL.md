---
name: systematic-debugging
description: Investigate reproducible bugs, failing tests, intermittent errors and unexpected runtime behavior before changing code. Avoid speculative fixes.
---

# Systematic debugging
1. Record expected vs actual behavior, reproduction, environment and recent relevant changes. If not reproducible, gather targeted evidence rather than guessing.
2. Inspect logs, traces, failing assertions, inputs and state at the failing boundary; minimize the reproduction.
3. Form a falsifiable hypothesis, test one variable at a time and locate the earliest incorrect state. Compare with a working path when useful.
4. Add or identify a regression check that fails for the observed defect when feasible. Fix the cause, not the symptom, within scope.
5. Re-run the reproduction and affected tests; confirm no new failure. Stop and report evidence if blocked or the allowed correction budget is exhausted.
Never silence errors, skip tests or change expected output to conceal the defect. Return cause, fix, verification and uncertainty.
