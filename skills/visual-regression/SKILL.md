---
name: visual-regression
description: Detect unintended visual changes in rendered interfaces using reviewed browser baselines and deterministic screenshot comparison. Use after UI implementation or visual changes, not for initial design approval.
---

# Visual regression
- Identify approved browser baseline, state, viewport, browser/OS version, fonts, theme, locale, DPR and synthetic seed. Figma exports are design references, not browser baselines.
- Stabilize data, time, fonts, motion and capture conditions. Use existing Playwright snapshot tools when available; otherwise use the toolkit's optional PNG comparator and reviewed packet.
- Compare without updating baselines. Missing approval, incompatible context or absent evidence is blocked, not a pass. Review any tolerance or mask with the human; do not hide critical UI areas or raise thresholds to pass.
- Inspect changed regions only when necessary. Record baseline/candidate revision, counts, evidence and exit status. Use design-reviewer only when semantic or visual judgment adds value.
- Separate intentional design changes from defects. A new baseline is a candidate until explicitly approved and reviewed in version control.
- Run relevant functional, responsive and accessibility checks separately; visual equality proves neither functionality nor accessibility.
Return concise evidence, failures and uncovered states. Never alter the approved baseline or criteria during verification.
