---
name: resilience-engineering
description: Design or review failure handling for unreliable networks, offline flows, dependency outages, retries, timeouts, duplicate delivery and recovery.
---

# Resilience engineering
- Map dependencies, failure modes and the business consequence of interrupted or duplicated operations. Define what must be consistent, recoverable or available.
- Set bounded timeouts; retry only transient failures with backoff/jitter and an explicit budget. Avoid retrying unsafe writes without an idempotency mechanism.
- Use explicit loading, error, stale and offline states as relevant. Optimistic updates require rollback/reconciliation; never show a critical write as confirmed before acknowledgment.
- For offline/queued work, define durable storage, deduplication, ordering, conflict policy, synchronization and user-visible status.
- Validate recovery with realistic failure injection, including partial success, duplicate requests and interrupted synchronization. Check logs without exposing sensitive data.
Report failure scenarios, mitigations and verification. Do not introduce queues, caches or circuit breakers without a concrete need.
