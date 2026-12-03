# Sandbox and Client Agent — M5

Run deterministic checks first; exploratory testing is optional for meaningful user journeys, not a replacement for QA or M6 regression selection.

1. Orchestrator classifies the task, records revision, criteria and persona, and chooses a bounded test scope. Reuse M4 approved references where available. Collect baseline measurements before multi-agent comparisons.
2. Operator uses sandbox-management and the [reference setup](../tooling/sandbox/README.md). Verify health, synthetic state, effective container network and parent capability restrictions. If browser-only access cannot be enforced, do not launch autonomous Client Agent; supervised local synthetic smoke is an alternative.
3. Use the client role and exploratory-testing for one persona at a time. Pass only allowed URL, task, criteria, seed, viewport and budget; not source code or credentials. Default: 20 browser calls, two screenshots, five minutes; stop on the first limit. These are instructions; host-level limits must be separately configured/monitored. No nested delegation.
4. Client reports observed outcomes and findings using the [report template](../templates/client-report.md). Screenshots only when relevant. QA handles deterministic reproductions and targeted tests; developer owns fixes. Design reviewer handles fidelity to an approved packet when needed.
5. Orchestrator prioritizes findings, fixes within approved scope and requests targeted verification. M7 will automate the correction loop; M5 is manual orchestration with the existing three-cycle policy.
6. Close browser, clean owned sandbox resources and retain only private necessary evidence. Record blockers and untested areas. Apply existing release gates independently.

Do not equate a successful UI walkthrough with security, concurrency, domain invariants or complete regression coverage.
