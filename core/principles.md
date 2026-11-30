# Engineering principles

1. **Simplicity first.** Prefer KISS and YAGNI. Reuse established components and patterns before introducing abstractions.
2. **Domain and architecture.** Model business invariants explicitly. Respect module boundaries and select architectural complexity based on actual needs.
3. **Evidence over assertions.** Claims about correctness, security, performance and visual fidelity require appropriate verification.
4. **Deterministic first.** Use linters, compilers, tests, scripts and structured inspection before delegating mechanical work to a model.
5. **Progressive disclosure.** Load relevant files and skill instructions only when needed. Do not attach entire repositories or replay long logs by default.
6. **Proportionality.** Risk determines review, planning and test depth. A small diff can still be critical.
7. **Security and privacy by design.** Least privilege, explicit trust boundaries, safe defaults, no secrets or real records in public artifacts.
8. **Human ownership.** Humans approve material product decisions, critical changes and release actions. Agents cannot change acceptance criteria to pass.
9. **Portability.** Keep shared knowledge tool-independent; isolate runtime-specific configuration. Pin adopted versions and preserve local overrides.
10. **Learning and delivery.** Default to concise delivery; in Learning Mode explain reasoning, alternatives, trade-offs and relevant fundamentals.

Use clear names in English, focused responsibilities and readable code. File length is a signal to inspect cohesion, not a reason to split mechanically. Comments should explain intent, constraints or non-obvious decisions.
