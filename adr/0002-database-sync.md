# ADR-0002: Database sync
Status: Accepted design
Date: 2026-10-22, updated 2026-12-25

## Context
Nerdawy answers from platform data (P1), so every source it relies on must be synced into the platform: stock, holds, the catalog, reviews and the retrieval index. Stale data means confident but wrong answers, and a wrong "in stock" wastes a reader's trip.

These sources change at very different speeds. Stock can change within minutes, while the catalog and reviews change over days or weeks. Stores also differ in capability: some have a POS system or API, some keep a spreadsheet, and some have no system at all.

## Decision drivers
1. Freshness of the data Nerdawy answers from (P1).
2. Reservations without conflicts, so a held copy is not sold to someone else (P4).
3. What each store can realistically support.
4. Build and operating effort.

## Options considered
### A. Batch everything
**Pros:**
1. Simple: one schedule for all data and all stores.

**Cons:**
1. Stock is only as fresh as the slowest batch, so Nerdawy often reports outdated counts (P1).
2. Holds can conflict with copies sold between syncs (P4).

### B. Real-time everything
**Pros:**
1. Freshest possible data.

**Cons:**
1. Smaller stores have no system to integrate, so they would be excluded.
2. Highest build and operating effort, including for data that changes weekly.

### C. Tiered by data type and store capability
**Pros:**
1. Each data type syncs about as often as it changes.
2. Each store syncs as fast as it can, and readers are told honestly what to expect.

**Cons:**
1. Several sync paths and tiers to build and maintain.
2. Lower tiers give a slower or less certain reservation experience.

## Decision
We choose Option C.

**By store tier:**

| Tier | Source | Stock is valid for | What the reader sees |
|---|---|---|---|
| 1 | POS or API | 5 minutes | Count and age. Approved requests join the next hold batch. |
| 2 | Daily upload | 24 hours | Count attributed to the daily file, with a call or next-day confirmation. |
| 3 | No system | Never shown as confirmed | The phone route. |

**By data type:**
- **Stock:** keep the store's own observation time and check it again before display. Expired, missing or future timestamps withhold the count.
- **Holds:** the App Backend queues requests the reader has approved. Every five minutes the Hold Batch orders them by timestamp, with request ID as the tie-breaker, and rechecks quantity and price. Retries are deduplicated by request ID.
- **Confirmation:** a hold is confirmed only after an atomic store hold or a manual acknowledgement. A timeout stays pending until reconciled. Readers get the result through the platform.
- **Catalog:** weekly. **Reviews:** approved reviews, weekly or monthly.
- **Retrieval index:** descriptions and reviews only, rebuilt from versioned records after each sync, including removals. Prices and stock are never embedded.

## Consequences
**Positive:**
- Stock stays fresh where stores can support it, and uncertainty is visible where they cannot.
- Competing requests in a batch are resolved the same way every time.
- Slow-changing data is not synced more often than needed.

**Negative:**
- Reservations stay pending until the store responds, even at Tier 1.
- Tier 2 and Tier 3 readers get a slower or manual path.
- Several sync paths and an index rebuild to maintain.

**Risks accepted:**
- Timestamp order settles conflicts inside a batch only. An in-store sale can still win, which is why the store must acknowledge the hold.
- A Tier 2 copy may sell before the next upload. The reader is told to call and verify.

**Sets:** P1's freshness limits: 5 minutes for Tier 1 and 24 hours for Tier 2.

## Revisit when
- Enough Tier 2 or Tier 3 stores adopt a POS or API to move up a tier.
- Hold conflicts or missed pickups rise, suggesting a shorter batch interval.
- Catalog or review data changes faster than the weekly sync.
