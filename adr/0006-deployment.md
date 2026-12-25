# ADR-0006: Reuse the existing cluster
Status: Accepted design, under an explicit assumption
Date: 2026-12-25

## Context
Nerdawy needs somewhere in Egypt to run its API, PII scrubbing, embeddings, session storage and background jobs (P5). We assume the fictional company already operates managed Kubernetes and PostgreSQL in Egypt, with a platform team that supports them.

Launch load is small: about 0.42 requests a second at busy times, and a retrieval index of about 4.2 GB including rebuild space. See [sizing](../docs/Nerdawy-sizing.md).

## Decision drivers
1. Personal data and embeddings stay in Egypt (P5).
2. 99.9% availability (P3).
3. Low operating effort for a small team.
4. Cost in proportion to launch traffic (P3).
5. Nerdawy must not slow down checkout or orders.

## Options considered
### A. Reuse the existing cluster and PostgreSQL
**Pros:**
1. No new platform to operate, and existing backups, monitoring and skills apply.
2. Stock, sessions and vectors sit in one database, so filters and search can be combined in SQL.

**Cons:**
1. Shared capacity: heavy search or index rebuilds could affect orders.
2. Requires careful isolation of roles and resources.

### B. A separate cluster for Nerdawy
**Pros:**
1. Strong isolation from the rest of the platform.

**Cons:**
1. Duplicates operations, security and cost for a small load.

### C. The existing cluster plus a dedicated vector database
**Pros:**
1. Search can scale and be tuned on its own.

**Cons:**
1. Another stateful service to secure, back up and keep in sync.
2. Hard to justify for an index of a few gigabytes.

## Decision
We choose Option A. The launch load does not justify a second platform or another database.

- **Online services:** two replicas each, spread across nodes. FastAPI scales on active requests. The PII Scrubber and embedding service scale on CPU.
- **Background work:** the Summary Worker scales on the age of its oldest job. Sync runs as CronJobs and evaluation as a Job.
- **Adaptor:** shared code, not a separate service.
- **Isolation:** the assistant's SQL role can only read platform views and use its own session schema.
- **Backups:** encrypted daily backups plus transaction log archiving, kept in Egypt.
- **Recovery:** restores are tested quarterly in isolation. Deletions are re-applied before access returns, then ownership, checkpoints and freshness cases are verified. Search falls back to lexical lookup while the index is restored or rebuilt.

## Consequences
**Positive:**
- Small added cost and no new platform to run.
- All personal data stays in the existing in-country environment.

**Negative:**
- Nerdawy depends on the shared cluster and database being healthy.
- Resource limits and SQL roles must be maintained.

**Risks accepted:**
- Search or rebuilds may compete with orders. Rebuilds are preferred off-peak, and contention is measured.
- The design rests on the assumption that this cluster exists. Without it, cost and effort must be estimated again.

**Sets:** SQL recovery targets of at most 15 minutes of lost data and 2 hours to restore, subject to drills.

## Revisit when
- Measured contention harms checkout or retrieval, which would justify a dedicated search store.
- Growth traffic exceeds what the shared cluster can reserve.
- A restore drill misses its targets.
- Local model hosting is adopted under [ADR-0001](0001-llm-hosting-and-routing.md).
