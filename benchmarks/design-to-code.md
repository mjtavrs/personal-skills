# Design-to-code pilot — M4

The public [fixture](fixtures/design-handoff/manifest.json) is synthetic, intentionally small, and has no human approval or live Figma origin. It exercises the offline metadata path without consuming MCP quota. Do not describe it as a Figma export or production design.

```bash
node tooling/validators/validate-handoff.mjs --fixture benchmarks/fixtures/design-handoff/manifest.json
```

Expected: one validated fixture screen; the same command without --fixture must fail. Tampering with reference bytes, unresolved decisions, duplicate screen IDs and path traversal must fail. Restore fixture after negative tests. A static SVG is the synthetic reference, not a browser rendering.

## Live pilot (pending)
Choose one bounded screen in a disposable or private consumer project, obtain explicit approval in Figma, export the reference and record viewport/revision. Collect single-agent baseline before multi-agent trials; do not compare different criteria. Run the design workflow with bounded MCP and then with local packet only (same revision). Capture actual browser screenshot, checks, review findings and human approval. Record tool calls, usage scope, elapsed time, corrections, acceptance results and actual paths; mark unavailable metrics rather than estimating. Do not publish private design URLs or screenshots.

A pilot passes only when the real Codex runtime reads the intended evidence, produces a functionally verified implementation and receives human review of any visual deviations. This repository cannot assert that the user's local Codex has connected to Figma. Live pilot and token comparison remain pending.
