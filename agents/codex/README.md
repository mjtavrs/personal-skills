# Codex agent adapters — M5

Six opt-in custom roles. Codex remains the orchestrator. The canonical files here are distribution artifacts, not automatically discovered agents.

| Role | Primary skills (if installed and relevant) | Contract |
|---|---|---|
| [architect](architect.toml) | planning-architect, domain-data-modeler, brainstorm-preflight | Plan and decisions; no edits |
| [developer](developer.toml) | clean-code-editor, systematic-debugging | Scoped changes and targeted checks |
| [code-reviewer](code-reviewer.toml) | code-review, secure-backend-review, privacy-compliance-review | Independent findings; no edits |
| [qa-engineer](qa-engineer.toml) | test-impact-analysis | Checks and evidence; tests only when explicitly assigned |
| [design-reviewer](design-reviewer.toml) | ux-flow-critic | Independent visual and usability findings; no edits |
| [client](client.toml) | sandbox-management, exploratory-testing | Bounded synthetic browser exploration; no edits |

## Installation and limits

Review the source commit. Copy selected TOML files into the consuming project's .codex/agents/ (or ~/.codex/agents/ for user scope); reconcile name collisions and existing files manually. Start a fresh trusted Codex session. Check the installed runtime version and verify that named agents can actually be spawned; never equate a thread label with confirmed custom-agent configuration.

Optional example for the parent .codex/config.toml, merging with existing settings rather than overwriting:

```toml
[agents]
max_concurrent_threads_per_session = 2
```

This bounds open child threads, not total invocations or tokens. Start with one child at a time; at most two parallel children only for independent work. Do not set a model or reasoning effort in the role files: inherit the parent/default settings until a measured reason exists to override them. No nested delegation in M3. A maximum of three correction cycles remains the policy default; stop earlier for blockers or budget.

See [official subagent documentation](https://learn.chatgpt.com/docs/agent-configuration/subagents) and [sample config](https://learn.chatgpt.com/docs/config-file/config-sample).

## Permission boundaries (important)

Current Codex custom agents inherit the parent's permissions, provider and MCP servers. Role instructions are not sandbox enforcement. Do not place sandbox_mode, approval_policy or mcp_servers overrides in these role files and assume they are effective. For technically enforced read-only review, use a separate parent session configured read-only, with write-capable connectors and tools unavailable and no secrets or real user data. Check the actual runtime policy. A developer session requires appropriately scoped write access. QA may need a disposable workspace for test outputs. If the necessary isolation is unavailable, report that limitation rather than claiming it was enforced.

The Client Agent is optional; require verified browser-only parent permissions and the [sandbox workflow](../../workflows/sandbox-client.md). If unavailable, stop or use supervised synthetic calls. Design reviewer remains optional; use the [design-to-code workflow](../../workflows/design-to-code.md). No actual role installation or permission configuration is provisioned here.

## Smoke tests

Use the [verification checklist](../../benchmarks/agent-foundation.md) in a disposable, non-production project. Syntax validation is not runtime validation.
