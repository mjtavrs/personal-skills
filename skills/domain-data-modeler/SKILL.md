---
name: domain-data-modeler
description: Design or review entities, value objects, aggregates, domain invariants, state transitions, relational schemas and data migrations. Use when business rules or stored data shape changes.
---

# Domain data modeler
1. Establish business vocabulary, bounded contexts where warranted, source of truth, lifecycles and valid transitions. Distinguish domain identity from persistence identity and value equality.
2. Model invariants explicitly; choose aggregate consistency boundaries based on atomic business operations, not table relationships. Use a simple model when DDD abstractions add no value.
3. Define cardinality, nullability, uniqueness, foreign keys and domain/database constraints. Consider concurrent writes, transaction boundaries and idempotency.
4. Check query patterns before adding indexes. Identify sensitive data, retention, audit needs and historical state.
5. For schema evolution, assess compatibility, backfill, validation, locking, rollback or forward recovery. Do not assume rollback is safe for destructive migrations.
Verify with invariant, invalid-transition, constraint and migration tests as applicable. Return model decisions, trade-offs and unresolved risks, not an unsolicited rewrite.
