# ADR-0006 · Reuse the existing cluster

**Accepted design under an explicit assumption.** The fictional SME already operates managed Kubernetes and PostgreSQL in Egypt. A new cluster or a dedicated vector service would duplicate operational work.

Start with two replicas per online service, spread across nodes. Scale FastAPI by active requests and the PII Scrubber and embedding service by CPU. Scale the Summary Worker by oldest job age. Use CronJobs for sync and a Job for evaluation. The Adaptor is shared code. Separate SQL roles restrict the assistant to read-only platform views and its own session schema. Add a dedicated search store only if measured contention harms checkout or retrieval.

Use encrypted daily backups plus transaction log archiving for SQL in Egypt. Target recovery point ≤15 min and restore time ≤2 h for SQL, subject to drills. Test quarterly in isolation, enforce deletions before restoring access, verify ownership and checkpoint versions, reload pinned metadata and replay freshness cases. Restore a validated index snapshot or use lexical lookup while rebuilding. Retain only permitted data and rotate temporary restore credentials.
