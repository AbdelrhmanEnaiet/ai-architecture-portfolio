# Nerdawy | Capstone design notes

**25 December 2026 · Working draft**
Read with the [governance pack](governance-pack.md), [memory ADR](../adr/0005-conversation-memory.md) and [dual-path view](../diagrams/C3-dual-path.svg).

## A. Reliability and governance

The aim is to help readers discover a suitable book and find a copy without wasting a trip. Measure a 10% relative lift in reservations per eligible user in a randomized exposure test. Hold relevance steady. These are targets. The demo does not measure business lift.

| Rank | Requirement | Decision when goals conflict |
|---|---|---|
| 1 | Privacy and authorization | Keep identifying data in Egypt. Block external calls if scrubbing fails. |
| 2, equal | Faithfulness ≥95% per language group | Abstain when evidence is insufficient. |
| 2, equal | Freshness for time-sensitive claims | Suppress expired stock counts even when faithfully retrieved. |
| 3 | Relevance ≥90% per group | Answer the supported part. Ask one focused question for missing constraints. |
| 4 | Full AI answer availability 99.9% | Track degraded replies separately. |
| 5 | First token p50 <1 s, p95 <5 s | Measure from request arrival to meaningful output. |
| 6 | Cost per conversation | Set an EGP cap after traffic and provider sizing. |

Use the existing P1–P5 and ADRs 0001–0004. Add ADR-0005. The governance checklist remains a launch review requirement.

## B. Proposed online workflow

Nerdawy primarily handles complex discovery and pickup requests. A planner extracts constraints and selects allowed capabilities. Application code enforces access, sequencing and business rules. The model cannot issue arbitrary SQL or reserve copies.

1. Authenticate in App Backend. Load the session and any authorized preferences in Egypt. Resolve relative dates in Cairo time.
2. Minimize and scrub the context. Use the Adaptor Layer for a single enrichment and planning call. Reject invalid plans. Clarify ambiguous editions or branches.
3. Look up known titles through structured data. For discovery, search descriptions and reviews. Merge candidates by edition. Apply hard price, branch and availability filters before ranking eligible options.
4. Refresh time-sensitive evidence before rendering. Generate descriptive text only from allowed evidence. Insert stock and reservation status using local templates. If a claim fails validation, omit it.
5. Send reservation requests to the App Backend approval flow. A user click authorizes a request. Store acknowledgement confirms the hold.

**Example.** A reader asks for a book like Red Rising under 700 EGP near Nasr City. Find similar titles, filter editions by price and branch, then validate the source timestamps. If only stale stock remains, explain the match and offer a store check. Never relax the budget silently.

## C. Offline data and memory

Sync Jobs populate the platform Database. Rebuild the Retrieval Index after catalog or review changes. Keep prices, stock and holds out of the text index. A proposed index record carries book ID, edition ID, source ID, source version, language, timestamp and embedding revision. Build a candidate index and validate it before switching readers. Retain the last known good revision for rollback.

| Source | Eligibility for stock reporting |
|---|---|
| Tier 1 | Up to five minutes old. Show report time. Revalidate at hold execution. |
| Tier 2 | Up to one day old. Label as a daily report and offer confirmation. |
| Tier 3 | Phone confirmation only. |
| Missing, expired or future timestamp | Withhold current availability. |

Use the original store observation time. Reindexing never refreshes it. Five-minute hold batches order requests by timestamp. A store-side conditional hold or manual acknowledgement is still needed to handle competing in-store sales.

See ADR-0005 for memory. Compare lexical plus multilingual dense retrieval against a book-first approach before choosing the retrieval unit. No retrieval choice is finalized.

## D. Evaluation and recovery

Preserve ADR-0004's English, Egyptian Arabic and mixed-language gates for both providers. Calibrate an independent judge against human labels. Add deterministic fixtures for stale counts, conflicting constraints and unauthorized requests. Block release on any false hold confirmation or cross-user disclosure in those tests. Track stale suppression, refusal on answerable questions, tool failures and per-language quality. Route consented, sanitized failures to human review before including them in regression tests.

Proposed recovery drill: restore SQL into an isolated environment in Egypt, verify ownership and compaction checkpoints, rebuild the index from pinned metadata, then run the freshness and permission tests before cutover. Record recovery time and data loss. Do not serve restored stock as fresh.

## E. Round 2 extension

Expose allowed read operations through typed contracts. Catalog search takes a query and filters. Stock lookup takes edition and branch IDs. Hold lookup takes a reference with ownership derived from the session. Apply role and ownership checks server-side. The Adaptor Layer isolates model providers. Record approval state separately from generated text. Writes require a separate authorized workflow.

## Evidence boundary

The [demo](../poc/README.md) tests a synthetic subset. The C3 view is a draft. It omits the planner's provider call and asynchronous summary worker. Add those before submission. Capacity, exact chunking and provider economics remain open.
