# Distribution CLI — M10

Requires Node.js >=18.3, npm and Git. Use a trusted local checkout. No remote npm package is published; no dependencies, network calls, model calls or automatic configuration are required for installation. Codex is the supported adoption priority. Claude-only and dual-runtime installation are experimental; actual runtime verification is deferred.

## Install the command

From a reviewed toolkit checkout (PowerShell):

```powershell
$env:PSKILLS_SOURCE = (Get-Location).Path
$ref = (git rev-parse HEAD).Trim()
npm install -g . --ignore-scripts --offline --no-audit --no-fund
pskills --help
```

Use the exact reviewed M9 or later commit containing the catalog; review the checkout before installing executable code. On macOS/Linux use export PSKILLS_SOURCE="$(pwd)" and ref="$(git rev-parse HEAD)". Configure PATH normally if npm's global bin is missing; on Windows use pskills.cmd if PowerShell blocks the npm script shim. Do not relax execution policy. The environment variable is session-local; set it again as needed or pass --source explicitly. Global installation is optional: node PATH/tooling/distribution/cli.mjs accepts the same commands.

## Install into a disposable project first

```powershell
New-Item -ItemType Directory -Force C:/temp/pskills-pilot | Out-Null
Set-Location C:/temp/pskills-pilot
pskills init --ref $ref --target codex --profile nextjs-nestjs --diff
pskills init --ref $ref --target codex --profile nextjs-nestjs --apply
pskills doctor
pskills install --workflow sandbox-client --dry-run
pskills install --workflow sandbox-client --apply
```

All mutating commands default to preview. --apply is explicit; --diff is preview-only and includes a bounded text replacement region (not a unified patch). --project PATH overrides cwd. Source and consumer must be separate directories, not nested. Install reads exact Git blob bytes at the locked revision, not mutable working-tree files. The catalog is at that revision. Git objects must already be present locally; fetch/review separately. No scripts are executed by the installer.

Profiles: minimal, web, nextjs-nestjs, electron, php, data-intensive, full. They select suggested modules; they do not detect architecture or configure framework commands. Modules: core (always), backend, resilience, performance, design-to-code, sandbox-client, intelligent-testing, controlled-autonomy, operational-autonomy. Operational autonomy brings controlled autonomy and intelligent testing, including M8 metrics. Multiple --workflow flags are allowed; adding modules preserves existing modules at the pinned ref.

The lock records version, target, commit, resolved modules and SHA-256 for each managed file. Files live in .agents/skills, .codex/agents and .pskills. Existing AGENTS.md and .codex/config.toml are never overwritten; an absent AGENTS.md receives a minimal bootstrap only during init. If manualAgentsMerge is true, manually reconcile project instructions and add a reference to .pskills/PROJECT-INSTRUCTIONS.md. Fill project-owned context and commands. Review installed files before starting a fresh Codex session. Check user-level duplicate skills and actual role discovery manually.

Use the original trusted checkout for complete tooling instructions and links to optional modules not installed. Installed workflow docs mirror source relative paths inside .pskills, except native skill/agent directories; some catalog/cross-module links require the checkout. Run installed scripts with the correct project-relative paths (e.g. node .pskills/tooling/testing/select-tests.mjs); create a reviewed project-specific impact map. No example impact map is copied because it refers to toolkit tests. Operational controller/adapters must execute from a trusted checkout outside the writable workspace, with private policy and evidence. Installation does not provision Codex authentication, MCP, CI, Docker, Python dependencies, isolation or approval.

## Update

Fetch/review the toolkit separately, then use a new exact commit:
```powershell
pskills update --ref $newRef --diff
pskills update --ref $newRef --apply
pskills doctor
```

Review the diff and back up or commit your consumer changes first. Update preserves the module set; --target both can add the second runtime at a reviewed M10 commit. Removing a runtime is blocked. Local edits, missing managed files, unmanaged collisions (even identical bytes), upstream removals and linked/case-alias paths block the plan. There is no force, uninstall or automatic conflict adoption in M9; reconcile manually using reviewed Git diffs. Never edit the lock simply to hide drift. A claim prevents concurrent installer invocations. Writes use per-file atomic creation/replacement and best-effort rollback for caught failures; abrupt process death can leave partial state and a claim. Inspect Git diff and restore from reviewed backup before removing a stale claim. Empty directories may remain. Do not run with untrusted concurrent writers. File hashes verify bytes, not authenticity or security.

On Windows, preserve LF for managed text when committing/checking out the consumer (review project .gitattributes, especially for the hash-bound SVG). Do not change hashes to conceal newline conversion. The installer copies exact blob bytes and doctor reports checkout drift. No automatic .gitattributes edit.

doctor verifies lock and installed bytes, reports manual AGENTS integration and runtimeVerified=false. It does not test runtime availability or permissions. Exit 0 for a valid preview/apply or clean file diagnostic; 2 for conflicts/blocked. A preview is not approval.

## Test

```powershell
npm run test:distribution
```

18 automated cases use temporary Git repositories with synthetic content. Linux package smoke: npm pack and offline global install into a temporary prefix, then pskills --help. Windows/macOS actual CLI and Codex discovery remain pending. See [pilot](../../benchmarks/distribution.md).

## Migration and environment diagnostics (M10)

Before init or update, run `pskills migrate --dry-run`. This is read-only and needs no lock. It scans direct project/user skill directories and configured Codex/Claude homes, reports legacy aliases, duplicate names, unmanaged canonical-name candidates, instruction links and skipped paths. It does not prove actual runtime discovery, compare against a remote version, inspect every plugin or delete files. Keep backups; move only reviewed obsolete copies outside discovery and preserve customizations. Existing AGENTS.md must be reconciled manually with `.pskills/PROJECT-INSTRUCTIONS.md`. Do not use migration output as permission to remove global skills that other projects need.

Doctor includes migration inventory and PATH presence for common executables. It does not run them, check login or certify isolation. Missing optional Claude/Docker dependencies do not prevent Codex installation. Keep the output private if it contains local paths.

For experimental Claude installation, use `--target claude` or `--target both`; existing CLAUDE.md is preserved and manualClaudeMerge signals the need to review an @AGENTS.md import. Both installs separate native copies, so check actual duplicate discovery. No Claude account or configuration is needed for --target codex. The experimental headless adapter stays in the trusted source checkout and is not wired into default policies.

Run `node tooling/distribution/smoke.mjs` from a committed M10 checkout to validate the real catalog. See [cross-platform pilot](../../benchmarks/cross-platform.md). The matrix is not evidence of actual Codex/Claude runtime discovery.
