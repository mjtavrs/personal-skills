# Project profiles

Profiles describe a consuming project's context, not universal rules. Keep real infrastructure names, confidential constraints, credentials and user data in private project-local files.

A profile should identify:
- Stack, architecture, dependencies and commands.
- Deployment model and resource/network constraints.
- Data classification, privacy, audit and authorization requirements.
- Reliability, recovery, performance and accessibility targets.
- Approved design references and existing components.
- Required checks and release approvals.

Example generic profile categories (not implemented adapters): web application, desktop/offline-first, serverless, shared hosting, data-intensive service. Do not assume the same trade-offs for every project. Record measurable constraints where available and explicitly mark unknowns.

M9 adds generic CLI profiles (minimal, web, nextjs-nestjs, electron, php, data-intensive, full). See [CLI instructions](../tooling/distribution/README.md); profiles select modules, not actual project configuration.
