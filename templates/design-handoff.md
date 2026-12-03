# Design handoff packet — v1

Copy [design-handoff.json](design-handoff.json) into the consuming project's private packet folder as manifest.json. The template is deliberately incomplete and unapproved. Copy approved reference screenshots into that same folder (PNG/JPG/WebP); use relative paths, never URLs as reference paths. No real project data in this public repository.

- id / revision: stable feature ID and human-readable immutable revision (record Figma version/date or export revision).
- source: figma with node-specific Design URL, or local with provenance of exported design.
- approval: draft until the human explicitly approves the referenced revision; record approver and date. A hash verifies bytes, not identity or human consent.
- screens: one entry per relevant frame/state/viewport; list behavior, reference path and SHA-256.
- tokens: semantic names and values; preserve project conventions and document mappings in code or supplementary private notes when necessary.
- components: design name, code component/path, status existing/planned/not-applicable. Verify mappings against the codebase.
- acceptance: stable criterion IDs and concrete checks; include keyboard, responsiveness and error/loading states as appropriate.
- openDecisions: unresolved decisions; must be empty before implementation. Record approved exceptions explicitly in criteria or behavior rather than hiding them.

On Windows PowerShell:
```powershell
(Get-FileHash .\reference.png -Algorithm SHA256).Hash.ToLowerInvariant()
```
On macOS/Linux use `shasum -a 256 reference.png` or `sha256sum reference.png`.

From the toolkit repository:
```bash
node tooling/validators/validate-handoff.mjs /path/to/manifest.json
```

Use --fixture only for synthetic test packets, never to bypass real approval. Record approval and evidence in version control where permitted; a changed reference requires a new review. Validate actual browser behavior separately. See [workflow](../workflows/design-to-code.md).
