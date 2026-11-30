---
name: clean-code-editor
description: Improve maintainability in a scoped implementation or refactor, especially oversized components, mixed responsibilities, duplication and confusing names. Not a general review of an unrelated diff.
---

# Clean code editor
- Preserve behavior unless a behavior change is explicitly requested; inspect callers and tests before moving responsibilities.
- Prefer English descriptive identifiers, existing conventions, focused functions, clear state ownership and simple control flow.
- Remove dead code, temporary debug logs and unused imports only within scope. Keep comments that explain intent, constraints or non-obvious behavior.
- For UI, separate rendering, domain rules and I/O when cohesion warrants it. Extract form sections, stateful hooks or repeated components around meaningful boundaries. A large file is a signal, not a line-count mandate; avoid premature reuse and unnecessary indirection.
- Preserve public contracts, accessibility and error handling. Run relevant lint, type checks and behavioral tests before/after where available.
Report the meaningful improvement, evidence and residual risk. Do not undertake unrelated cleanup.
