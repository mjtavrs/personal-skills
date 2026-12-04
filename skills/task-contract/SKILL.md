---
name: task-contract
description: Prepare a bounded operational autonomy task proposal and compile it against a reviewed project policy for noncritical work. Use only when controlled execution is explicitly requested, not for routine direct edits.
---

# Task contract
- Read project instructions, approved criteria, risk and scope. T0 is direct; T3 is supervised. Default to direct T1; use controlled execution only when useful and authorized.
- Locate the approved project policy, trusted controller and commands; do not invent or modify them to obtain a pass. If unavailable, report the gap and use manual workflow.
- Identify existing editable files, mandatory protected inputs and additional protected tests, baselines, maps or configuration. Confirm scope completeness; new/deleted files require a separately reviewed manual task in M7.1.
- Create the task proposal (tier, task, criteria path, editable, protected, optional iteration IDs). The policy alone supplies commands and budgets; use full checks if impact is uncertain.
- Compile with operational.py generate in a private operator directory; inspect the resulting draft and get explicit execution authorization. Never invoke live adapters or grant a new budget just because generation succeeded.
- On interruption, report the checkpoint, last failures, accumulated attempts/time, remaining work and whether resume is eligible. Require explicit renewed authorization and stopped-process verification; do not reset history or retry boundary violations.
