---
name: performance-optimization
description: Investigate measured performance regressions, slow queries, excessive bundle size, resource usage or explicit latency budgets. Do not optimize without evidence.
---

# Performance optimization
- Define metric, workload, environment and target. Capture a repeatable baseline with suitable instrumentation (profiler, query plan, browser trace, timings or resource metrics).
- Distinguish network, CPU, memory, I/O and rendering bottlenecks. Identify the dominant cause; do not infer a production bottleneck from an unrepresentative local run.
- Change the smallest relevant bottleneck. Consider caching semantics, invalidation, query/index trade-offs and memory/latency costs as relevant.
- Repeat the measurement with comparable inputs, environment and warm/cold conditions. Check correctness and regressions.
- If measurement is unavailable, report a hypothesis and measurement plan, not a claimed improvement.
Return before/after evidence, command or workload, limitations and next bottleneck only if warranted.
