# Design-to-code — M4

For substantial UI work, apply the [design gate](../core/quality-gates.md) and [agent policy](../core/agent-policy.md). This workflow is manual orchestration, not an automatic agent runner.

## 1. Design and approval
Design outside the implementation session; use semantic layers, Auto Layout, reusable components, variables and annotated states when possible. Record the exact frame/node and revision. Human approval is explicit, never inferred from a generated frame. A change to the approved design invalidates affected packet evidence and requires review.

## 2. Handoff (one packet per bounded feature)
Use design-handoff and the [template](../templates/design-handoff.md). Save the manifest and reference images under a private project path such as docs/design/<feature>/<revision>/. Map Figma elements to actual existing code components and semantic tokens (manual mapping is supported; Code Connect is optional). Include interaction/state behavior, viewport, acceptance and open decisions. Record a human approval only after it occurs. Validate locally using the toolkit's handoff validator; do not confuse structural validity with approval authenticity.

## 3. Retrieval budget
Reuse a matching, hash-verified approved packet before MCP calls. On a cache miss, retrieve the exact node via get_design_context and its visual reference (reuse any image already returned); use get_screenshot only if needed. If context is too large, narrow via metadata or child node; request variables/assets selectively. Start with a budget of three read calls per packet, including retries, not a promise of sufficient quota. Ask before exceeding the budget; do not retry quota or auth failures blindly. Track calls and result sizes where available. Use offline exports when access, quota or context is a blocker; stop if the evidence remains inadequate. Never commit raw MCP responses, temporary asset URLs or credentials.

## 4. Implementation
Use figma-to-code only when the packet is approved and sufficient. The main agent implements by default; delegate a bounded work package only when useful. Verify existing components and tokens before creating new ones. Preserve project architecture and domain contracts.

## 5. Review and evidence
Capture the actual UI at the same viewport, theme, data and state as the approved reference. Stabilize fonts, animations and dynamic data; document browser/DPR and known differences. Use deterministic checks for dimensions, overflow, accessibility and interactions first. Use the optional design-reviewer for meaningful visual uncertainty, with references and compact evidence. Report each mismatch with expected/actual, severity and criteria; do not change the approval or baseline to pass. Fix only in-scope findings, respecting correction limits. Human review is needed for material deviations or baseline adoption.

Initial Figma-to-browser comparisons are not pixel-perfect regression tests: rendering engines, fonts and anti-aliasing differ. After browser implementation is accepted, M6 adds browser-to-browser regression selection and baselines. Do not substitute visual review for functional checks.

## 6. Exit gate
Approved revision identified; acceptance criteria checked; actual evidence attached privately; no unresolved blocking mismatch; relevant project tests run; limitations explicit. A structurally valid fixture is not a completed live Figma/Codex trial.
