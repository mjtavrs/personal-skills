# Local sandbox — M5 reference implementation

The synthetic Projects page has two seed records, creation, case-insensitive duplicate rejection, filtering and empty/error states. Changes live in browser memory and reset on reload. No backend database, real accounts, Figma approval or production integration is implied.

## A. Deterministic checks (without Docker)

Requirements: Node.js 18+; for optional browser smoke Python 3.11+ and Playwright. From repository root:

```powershell
node --test tooling/sandbox/fixture/server.test.mjs
```

For optional browser smoke, use a dedicated virtual environment and install Playwright from the official package. Record its version before comparison; do not silently update between runs.

```powershell
python -m venv .venv-m5
.\.venv-m5\Scripts\python -m pip install playwright
.\.venv-m5\Scripts\python -m playwright install chromium
.\.venv-m5\Scripts\python tooling/sandbox/smoke.py --capture
```

On macOS/Linux use .venv-m5/bin/python instead. The smoke starts a loopback server on a free port, checks six groups of behavior, terminates the server and closes the browser. Captures a trace and attempts a screenshot on failure; --capture also saves one success image. Artifacts are in an OS temp directory; keep them private and delete after review. This host smoke is **not** an isolated security environment; only use this trusted synthetic page. Never relax host/browser restrictions to force it to pass.

## B. Isolated Docker reference + Playwright MCP

Requirements: Docker Desktop or Docker Engine with Compose v2, Codex CLI/extension with MCP, and trusted reviewed fixture. Pre-fetch images before creating the internal network; record exact image digests (or replace the image tag with a verified digest in a private copy). The default MCP tag is mutable; do not compare benchmark runs with different image digests. No automatic pull during MCP startup.

```powershell
docker pull node:22-alpine
docker pull mcr.microsoft.com/playwright/mcp:latest
docker image inspect node:22-alpine --format '{{index .RepoDigests 0}}'
docker image inspect mcr.microsoft.com/playwright/mcp:latest --format '{{index .RepoDigests 0}}'
New-Item -ItemType Directory -Force tooling/sandbox/artifacts | Out-Null
docker compose -p pskills-m5 -f tooling/sandbox/compose.yaml config
docker compose -p pskills-m5 -f tooling/sandbox/compose.yaml up -d --wait app
docker compose -p pskills-m5 -f tooling/sandbox/compose.yaml ps
```

On Unix use mkdir -p tooling/sandbox/artifacts. The upstream browser image runs as its non-root node user; on native Linux ensure the dedicated artifact directory is writable by that user without granting broad permissions. Never mount the project root, home, Docker socket, secrets or real records into the browser. Use a fresh artifact folder/run and do not share it with other tasks.

Copy [the MCP example](codex-mcp.example.toml) into a dedicated test session's Codex configuration, replacing the absolute path (forward slashes work on Windows). The command starts a disposable browser container over stdio. Do not publish an MCP HTTP port. Verify tool names and the actual exposed allowlist before starting; if a runtime ignores the allowlist or exposes arbitrary code execution, stop. The pilot requires no Figma or production connector. Close the MCP session to stop the browser. Do not run two sessions under the same project name or reuse a live browser profile.

## C. Safety checks before agent exploration

- Check Compose config and actual running containers: the network is internal, neither service publishes ports, browser mounts only artifacts, no privileged container, host networking, Docker socket or sensitive env; app mounts only synthetic fixture read-only.
- Inspect network membership and verify the browser can reach app:4173 and has no external route using an operator-approved harmless test target; never probe production or metadata services. Record actual results, not just config.
- Confirm the dedicated parent session cannot mutate source or access other connectors, credentials, host shell/Docker commands or external systems. The TOML role and MCP tool allowlist do not enforce those parent restrictions. If the runtime cannot enforce browser-only capabilities, do not delegate autonomously; a human may perform the synthetic pilot with supervised MCP calls.
- The upstream MCP Docker image may disable Chromium's native sandbox; use only trusted local fixture content and do not treat containers as a hardened multi-tenant boundary. The MCP origin allowlist is a convenience restriction, not egress isolation.
- No arbitrary JS/evaluate, browser file upload, downloads of untrusted content or reusable authentication state. Keep evidence synthetic. Never weaken the isolation to make a test pass.

## D. Run and stop

Use [the pilot](../../benchmarks/sandbox-client.md), one persona and an explicit action budget. Target URL from the browser container: http://app:4173 (not localhost). Use snapshots for navigation and a screenshot only at a failure or relevant checkpoint. Trace/video recording is optional in the project's deterministic Playwright suite; this MCP config does not automatically record video or trace. Console/network evidence should be filtered and redacted.

Close the Codex MCP session/browser first, then:

```powershell
docker compose -p pskills-m5 -f tooling/sandbox/compose.yaml down
```

This stops/removes this reference project's containers/network; no broad Docker prune. Inspect leftover containers before deleting anything. Review and remove only the dedicated artifacts after use. Changes are synthetic and browser-memory-only. A new project must provide its own isolated dependencies, disposable database, fixture seed/reset and test commands. Do not copy production compose settings blindly.

References: [Playwright MCP](https://github.com/microsoft/playwright-mcp), [Playwright recording options](https://playwright.dev/docs/test-use-options), [Codex MCP settings](https://learn.chatgpt.com/docs/extend/mcp). Docker/MCP end-to-end and actual Codex restrictions require local verification.
