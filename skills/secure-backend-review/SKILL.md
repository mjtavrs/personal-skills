---
name: secure-backend-review
description: Review technical security of changed endpoints, authentication, authorization, uploads, queries, integrations and trust boundaries. Exclude purely visual changes without security impact.
---

# Secure backend review
Treat external input and client state as untrusted. Review the changed surface and relevant callers.
- Verify authentication, deny-by-default authorization and object/tenant ownership at the appropriate server boundary. Test cross-user access and privilege escalation.
- Validate types, bounds and allowed fields; check injection, unsafe queries, file handling, SSRF and output encoding where applicable.
- Verify secret handling, sensitive response fields, error disclosure, log redaction and dependency trust. Evaluate abuse controls and session/token lifecycle when relevant.
- Check server-side business invariants, concurrency and replay/idempotency for sensitive actions.
- Use safe local negative tests; do not probe production or real accounts. Findings must include severity, evidence, affected location, impact and correction. Distinguish confirmed issues from hypotheses.
Review only unless changes are authorized. Never declare the system secure based solely on this scoped review.
