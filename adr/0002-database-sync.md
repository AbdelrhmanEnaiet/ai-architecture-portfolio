# ADR-0002 · Platform synchronization

**Accepted design.** A single batch schedule makes inventory stale. Universal real-time connections exclude smaller bookstores. Use tiered ingestion into the platform Database.

Tier 1 sources refresh within five minutes. Tier 2 uploads remain eligible for 24 hours with explicit daily-file attribution. Tier 3 requires a call. Preserve the source observation time. Refresh catalog entries weekly and approved reviews weekly or monthly. Synchronize removals and rebuild the text index from versioned records. Never embed prices or stock.

The App Backend queues approved requests. Every five minutes the Hold Batch orders them by timestamp with request ID as tie-breaker. Revalidate quantity and price, deduplicate retries by request ID and confirm only after an atomic store hold or manual acknowledgement. A timeout remains pending until reconciled. Readers receive updates through the platform. Review batch intervals when conflicts or missed pickups rise.
