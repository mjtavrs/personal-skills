# Intelligent testing tools — M6

## Test plan (Node.js 18+ and Git)

From the repository root, on a clean committed branch with main as ancestor:

```powershell
node tooling/testing/select-tests.mjs . tooling/testing/impact-map.json main iteration T1
node tooling/testing/select-tests.mjs . tooling/testing/impact-map.json main merge T2
```

The first command can return selected or full. The second always returns full. JSON includes base/head commit, paths, reason, ordered groups and argv suggestions. Exit 0 means a plan was produced, not tests passed; exit 2 is blocked configuration, requiring manual full validation. No test command is executed by the selector.

The included [impact-map.json](impact-map.json) maps this toolkit's existing checks. In a consuming project, copy/adapt it as a tracked reviewed file, list every required group in full, map exact repo-relative file paths or directory prefixes ending in / (case-sensitive, no glob), and include transitive consumers, shared dependencies and critical paths. Review group commands against existing project scripts and run from project root. An external map, changed map, unknown paths, deletes, unsupported statuses, dirty/untracked worktree, non-ancestor base or Git failure expand to full. A clean committed diff is deliberately required for selective mode; use native targeted commands or manual full checks while editing rather than bypass the guard. Ignored generated files are not tracked by Git; document relevant external/runtime dependencies and broaden if they change. Do not use a shallow, incomplete or untrusted diff as proof of impact.

The full list is only as complete as the reviewed map; it never substitutes for project CI, security, build, platform or other required checks. A new project must explicitly add its visual regression scenarios and any required Docker/agent smoke. For this toolkit, the visual group tests the comparator, not actual screenshots; browser group needs the M5 Playwright setup. Docker/MCP validation remains separate. See [workflow](../../workflows/intelligent-testing.md).

## Visual comparison (Python 3.11+ and Pillow)

Prefer native Playwright Test screenshot assertions if a project already has them. See [visual comparisons](https://playwright.dev/docs/test-snapshots). Keep baseline updates out of normal CI, require review of new snapshots and verify missing baselines fail rather than silently accepting them. The optional comparator below supports projects using Python Playwright or already exported browser PNGs. It is a strict RGBA channel-difference check, not perceptual similarity.

In the M5 virtual environment (or a dedicated venv) install the additional dependency:

```powershell
.\.venv-m5\Scripts\python -m pip install Pillow
.\.venv-m5\Scripts\python -m unittest discover -s tooling/testing -p test_visual_compare.py
```

Use the matching interpreter for comparison. Record Python, Pillow, OS/browser versions and capture settings; pin them in the consuming project for repeatability.

1. Capture a browser screenshot at a fixed viewport and state using the existing suite (M5 smoke --capture is a starting point). Stabilize fonts, motion, data and timing. Use viewport-only PNG at device pixel scale; no resizing or masking by default.
2. Keep candidate and baseline in private, separate directories. Copy [visual-baseline.json](../../templates/visual-baseline.json) as a draft manifest. Fill revision, context fields and exact PNG hash (PowerShell Get-FileHash -Algorithm SHA256; lowercase). The environment string identifies the pinned capture configuration including font bundle and browser flags. Record real settings, not guessed ones.
3. Human reviews the candidate against approved UX and functional results, then records approval status, revision, digest and approver; commit reviewed PNG and manifest where permitted. Default both tolerances to zero. Review changes to context, threshold or baseline in a separate diff. Metadata is not proof of genuine approval.
4. For the next capture, create actual.json with version, revision, identical context and image path/hash. No approval or thresholds are needed for actual. Never copy the old hash for new bytes.
5. Compare (use fresh diff path):

```powershell
.\.venv-m5\Scripts\python tooling/testing/visual_compare.py path/to/baseline.json path/to/actual.json --diff path/to/new-diff.png
```

Exit codes: 0 pass, 1 changed pixels exceed approved max, 2 blocked (missing file, unapproved baseline, hash/context mismatch, invalid metadata etc.). A failure diff highlights changed pixels in pink. It is written only for a failed comparison and never overwrites an existing file. A pixel differs if any RGBA channel differs by more than channelTolerance; maxChangedPixels is an absolute count, never an automatically adjusted threshold. The comparator verifies PNG bytes and dimensions against viewport × DPR and requires matching context fields. It never updates a baseline. Exact context equality does not prove the images were captured truthfully. Never use a Figma export as a browser regression baseline. Visual pass is not a functional or accessibility pass.

## Toolkit self-checks

```powershell
node --test tooling/testing/select-tests.test.mjs
python -m unittest discover -s tooling/testing -p test_visual_compare.py
```

The second requires Pillow; use the venv interpreter if installed there. These tests generate temporary fixtures, not approved real product baselines. No browser, Docker, external MCP or tokens are required for these two suites. Real browser capture and integration in consumer CI remain separate.
