# Experimental Claude Code headless adapter

Not required for Codex use. Live integration is deferred. The six mocked cases verify Python argument construction and report handling, not runtime behavior.

The source checkout contains claude_adapter.py. It is not enabled by the project installer or distributed into the default Codex policy. A future Claude pilot must use separate authenticated configuration directories, actual reviewed executable paths, the controller outside the writable workspace, and independently verified isolation. Review supported flags against the installed Claude version; if any restriction is unsupported, stop. Do not remove safety flags to make a pilot pass. Consult https://code.claude.com/docs/en/cli-reference and https://code.claude.com/docs/en/headless.

The adapter requests restricted print mode, no MCP, no shell or delegation tools, separate read/write and read-only tool sets, explicit verified-pilot authorization, bounded turns and structured JSON. These requested restrictions are not a guarantee of filesystem or runtime isolation. Private result logs may contain sensitive data. Controller subprocess timeouts do not kill all descendants reliably.

M8 metrics are Codex-specific. Do not enable max-observed-tokens with Claude or mix its usage with Codex; missing Codex telemetry blocks the next model call. Claude usage accounting and a real pilot remain deferred.
