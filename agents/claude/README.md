# Claude Code adapters — M10 (experimental)

Six provider-specific Markdown roles mirror the Codex roles. Install with pskills --target claude or --target both. Portable skills are installed in .claude/skills and agents in .claude/agents. Claude Code may also discover other skill directories, so inspect actual runtime discovery and duplicates. See [subagents](https://code.claude.com/docs/en/sub-agents), [skills](https://code.claude.com/docs/en/skills), and [project instructions](https://code.claude.com/docs/en/memory).

The model is inherited. Architect, code-reviewer and design-reviewer are limited to read/search tools. Developer and QA can use local shell and edit tools, subject to approved scope and actual permission settings. QA edits tests only when explicitly assigned. Client names the dedicated pskills_playwright MCP server; verify actual exposed tool list and browser-only permissions before use. No agent may delegate. Tool lists are not a hardened sandbox, and managed/runtime permissions can affect behavior. Never enable bypass permissions. Do not install MCP servers, hooks or credentials automatically.

Start a fresh trusted session, inspect /agents and skill discovery, and test a synthetic task. The headless controller adapter uses separate fresh sessions with deliberately narrow tools instead of invoking these named roles. Live compatibility and independence require a pilot.

Codex is the adoption priority. Actual Claude validation is deferred; see [experimental headless adapter](../../tooling/autonomy/CLAUDE-EXPERIMENTAL.md).
