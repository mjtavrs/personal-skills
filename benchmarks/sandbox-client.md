# Sandbox client pilot — M5

This is a synthetic reference app, not a live project or approved Figma implementation. Run the [setup](../tooling/sandbox/README.md) and select the Manager persona, 360×640 viewport, synthetic data only.

| ID | Expected behavior |
|---|---|
| AC-1 | Atlas Demo and Harbor Demo initially appear. |
| AC-2 | Submit blank: clear required-field message and focus on Project name. |
| AC-3 | Create Orion Demo with Enter: one new record; case-insensitive duplicate is rejected. |
| AC-4 | Filter missing: empty feedback; filter atlas: only Atlas Demo. |
| AC-5 | At 360px no horizontal overflow; reload restores two seed records; no uncaught page errors. |

For an exploratory run, the agent should test the criteria through permitted UI actions, not use source code, test scripts or arbitrary evaluation. Mark overflow/page errors unverified if available browser evidence cannot establish them. Do not read the deterministic smoke before exploration if comparing discovery. Use [personas](../templates/client-personas.md) and [report](../templates/client-report.md).

## Smoke and evidence

- HTTP fixture: node --test tooling/sandbox/fixture/server.test.mjs
- Optional browser: python tooling/sandbox/smoke.py --capture (install Playwright as documented).
- Actual Docker/MCP: check effective network/mounts and tool allowlist, then navigate through named client in a verified restricted parent session or supervised calls. Record startup, health, access boundary and cleanup evidence. Do not intentionally contact external systems without authorization.
- Compare same fixture revision, criteria, browser/image versions, model/effort and usage scope. Record time, tool calls, input/output tokens if exposed, findings, false positives, human interventions and criteria outcomes. Do not confuse agent walkthrough with deterministic test results.

## Authoring validation

Linux, Node v22.16.0: HTTP test passed (three subtests plus parent). Browser smoke reached health, but Chromium navigation failed with ERR_BLOCKED_BY_ADMINISTRATOR; screenshot failed, failure trace was written. This is an environment blocker, not a successful UI run. Docker was unavailable. Actual Windows/browser, Compose isolation, Codex named role discovery, enforcement and usage metrics remain pending.
