# Intelligent testing evaluation — M6

Authoring environment: Linux, Node v22.16.0, Python 3.13.5, Pillow 12.3.0. Ran the selector suite (5 TAP tests passed, including temporary real Git history) and visual comparator suite (8 unittest cases passed, synthetic PNGs only). Live Windows verification and real browser baseline comparison are pending. No token/time savings are inferred.

## Pilot
- Use a representative private consumer project; establish a reviewed full test map and stable baseline revision.
- Compare full vs selected iteration checks against the same change, dependency graph, environment and accepted criteria. Run full afterwards to identify failures missed by selection; record false negatives, duration and selection rationale. Include known critical changes, unknown paths, deletes and dirty state to verify fallback.
- For visual validation capture an approved baseline and identical repeat in pinned environment; then introduce a controlled synthetic UI change, capture candidate, and verify diff/failure without baseline mutation. Include context/hash/approval mismatch and restore fixture.
- Record starting revision, actual commands/exit codes, tests run/passed/failed/skipped, selection ratio, elapsed time, missed failures, visual changed pixels, human review and usage scope if exposed. Distinguish deterministic runtime from model consumption. Report blocked and incomplete cases.
- Keep the full merge/release gate. Do not change acceptance, tests or thresholds to manufacture savings. Compare live results in M8.
