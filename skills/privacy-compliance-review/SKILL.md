---
name: privacy-compliance-review
description: Assess privacy and data-governance impact of changed personal-data collection, retention, access, logging, exports or third-party transfers. Not a general technical vulnerability review.
---

# Privacy and compliance review
- Map personal data categories, purpose, collection, storage, recipients, deletion and cross-border transfers when relevant. Minimize collection and access.
- Identify applicable jurisdiction, organizational rules and required approvals from project evidence; do not invent legal obligations or assume a lawful basis.
- Check retention/deletion behavior, redaction, least privilege and audit needs. Audit events should avoid unnecessary sensitive payloads and have controlled access.
- Review exports, test fixtures, logs and screenshots for unintended disclosure. Use synthetic data in development and review evidence.
- Flag uncertain legal interpretations for the responsible privacy/legal stakeholder; do not claim legal compliance from code inspection alone.
Return findings, data-flow evidence, risk and remediation. Technical exploit review belongs to secure-backend-review when warranted.
