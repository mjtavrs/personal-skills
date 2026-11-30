---
name: design-handoff
description: Prepare a bounded implementation handoff from approved Figma frames or other design references. Use before substantial UI implementation, not to redesign an approved interface.
---

# Design handoff
- Establish approved screen/frame IDs or references, revision/date, target viewport(s), user flow and acceptance criteria. Mark unknown or unapproved decisions and ask only material questions.
- Retrieve only relevant nodes or exports if the design tool is available. Prefer existing component mapping, design tokens and semantic structure over full-file dumps. If access is unavailable, use supplied evidence and state the gap.
- Capture layout behavior, typography, spacing, colors, component variants, interactions and loading/empty/error/success states as relevant. Document responsive and accessibility intent; do not infer hidden behavior from a screenshot.
- Map design components to existing code components and list genuinely missing ones. Preserve approved tokens; escalate conflicts with existing architecture or accessibility rather than silently redesigning.
- Provide a compact handoff with references, mapping, state/interaction requirements, acceptance checks and open decisions. Keep sensitive screenshots out of public artifacts.
This skill specifies the handoff, not Figma automation or implementation. Validate actual UI separately against approved references and browser behavior.
