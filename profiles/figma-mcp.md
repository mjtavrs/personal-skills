# Figma MCP — optional integration

Official [remote setup](https://developers.figma.com/docs/figma-mcp-server/remote-server-installation/), [tool guidance](https://developers.figma.com/docs/figma-mcp-server/tools-and-prompts/), [file structure](https://developers.figma.com/docs/figma-mcp-server/structure-figma-file/) and [limits](https://developers.figma.com/docs/figma-mcp-server/plans-access-and-permissions/).

Prefer the official Figma plugin for the Codex app. For Codex CLI (or the Codex extension using its own configuration), follow the official setup:
```bash
codex mcp add figma --url https://mcp.figma.com/mcp
codex mcp list
```
Authorize in the browser when prompted and start a fresh trusted session. If the server already exists, inspect rather than adding duplicate configurations. Cursor's own agent MCP configuration is separate from Codex. The ChatGPT Figma connection does not prove the local Codex connection. Do not copy access tokens to the repository.

For Starter, the remote server is the viable option; Figma documents up to 20 monthly read calls, and limits may change. The desktop server requires an eligible paid/education seat. The toolkit does not require Code Connect or a paid plan. Manual component mapping and local exports are first-class alternatives. Figma write tools are not needed for Codex implementation; restrict tools where supported, and do not assume prompt-only restrictions are isolation.

Use official Figma skills if needed, but avoid loading duplicate implementation instructions for the same task. No server is installed automatically by this toolkit. Verify actual permissions and available tools; use the [workflow](../workflows/design-to-code.md) for quota fallback and review.
