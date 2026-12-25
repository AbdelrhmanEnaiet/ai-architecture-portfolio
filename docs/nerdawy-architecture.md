# A / Governance and priorities

## Nerdawy at Khaznet Kotob

Khaznet Kotob is a hypothetical Egyptian book broker. Nerdawy helps readers compare titles in Egyptian Arabic, English or both, then find a copy near them. A reader who crosses Cairo on the strength of a stale count bears the cost of a wrong answer.

### Business outcomes and ranked requirements

Measure a 10% relative lift in confirmed reservations per eligible user in a randomized rollout. Compare equal time windows and monitor abandonment and failed pickups alongside relevance. The following are targets.

|Rank|Commitment|Decision when goals conflict|
|---|---|---|
|1|Privacy and access|Block external calls when scrubbing fails.|
|2|Faithfulness and freshness|Require ≥95% faithfulness in each language group. Withhold expired counts.|
|3|Helpfulness|Target ≥90% relevance and ≤20% refusal on answerable questions.|
|4|Availability|Aim for 99.9% full answers. Track degraded replies separately.|
|5|Latency|First useful token at p50 <1 s and p95 <5 s.|
|6|Cost|Target ≤0.50 EGP mean inference cost per launch conversation.|

### Five principles guide six decisions

P1 requires current evidence. P2 answers the actual request. P3 bounds latency and cost. P4 puts reader fit before margin and requires explicit approval for a hold request. P5 minimizes personal data and keeps identifiable records in Egypt.

|ADR|Decision|Trade-off|
|---|---|---|
|0001|Two hosts behind one adaptor|Independent outages, shared model weaknesses|
|0002|Tiered sync and pending holds|Slower confirmations at less connected stores|
|0003|Local rules, NER and catalog exceptions|Names in mixed text remain a risk|
|0004|DeepEval and Python checks|Human calibration still required|
|0005|Recent turns plus typed summary|Compaction can lose context|
|0006|Reuse existing Kubernetes and SQL|Shared capacity requires isolation|

### Architecture Review Board and PDPL checklist

Before launch, Privacy verifies purpose, notice, retention, deletion, provider terms and any required transfer approvals. Security verifies ownership checks, redaction and secrets. Engineering tests recovery, latency, failover and both model routes. Product signs off on quality and booking controls. These checks remain open until evidence is recorded.

# B / System context

## What the assistant can promise

A reader asks for a copy of Red Rising in Nasr City. Nerdawy can report when the store last saw it. A reservation becomes reliable only after the store acknowledges a hold.

![C1 system context](../diagrams/C1-context.png)

### A stock report has an expiry time

|Store connection|Freshness policy|Reader experience|
|---|---|---|
|Tier 1, POS or API|At most five minutes|Show count and age. Queue approved requests for the next hold batch.|
|Tier 2, daily file|At most 24 hours|Attribute the count to the file. Offer a call or next-day confirmation.|
|Tier 3, manual|No confirmed count|Provide the phone route.|

Validate the store observation time again before display. Missing or future timestamps fail closed. A successful index rebuild cannot refresh inventory. If the store cannot be reached, preserve useful book information and explain how to verify stock.

### Reservation ownership

The App Backend checks the authenticated reader and presents the proposed edition and branch. A click authorizes a request. The five-minute Hold Batch orders competing requests by timestamp and stable request ID, then rechecks stock. An atomic store hold or manual acknowledgement resolves competition with in-store sales. Notify the reader only after recording the result.

# B / Deployment and failure handling

## Services in the existing Egypt cluster

The design assumes an established platform team and a managed Kubernetes cluster in Egypt. Personal records, embeddings and operational state stay in-country. The amber services require separate approval.

![C2 service deployment](../diagrams/C2-deployment.png)

### Scaling follows the work

Run two replicas each for FastAPI, local scrubbing and CPU embedding at launch. The shared Adaptor library calls the internal PII Scrubber before sending any request. Scale the API on active requests and local inference on CPU. Bound concurrency by SQL connections and provider quotas. Workers claim SQL jobs with leases and retry safely after a crash.

### What happens during an outage?

|Failure|Response|
|---|---|
|Provider timeout|Try the approved fallback once within the remaining deadline, before streaming. If both fail, limit replies to verified local lookups.|
|Encoder or index|Try lexical search. Disclose reduced discovery coverage or ask for a title.|
|SQL or scrubber|Suppress unverifiable data. Block external traffic when redaction is unavailable.|
|Worker backlog|Keep uncompacted turns until expiry. Clarify if context cannot fit safely.|

### Day-one scope

Reuse SQL job tracking and scheduled workers. Add a dedicated queue only if backlogs break the sync target. Split retrieval storage if measured contention affects orders. Defer Redis, a new cluster and local generation GPUs.

# B + C / Ingestion, inference and memory

## How a follow-up changes the search

After a reader asks about Nasr City, “What about Giza?” keeps the title and changes the branch. The application must query Giza again even if the title already appears in memory.

![C3 dual path](../diagrams/C3-dual-path.png)

### Catalog and review retrieval

Sync catalogs weekly and approved reviews weekly or monthly. Index descriptions and individual reviews without inferring attributes from full books. Keep short items whole. Split long items at paragraph boundaries with 480 content tokens and 64 overlap. Store book, edition, source, language, timestamp, content hash and model revision. Remove withdrawn sources before publication.

Resolve exact ISBNs with SQL. For discovery, combine lexical and multilingual pgvector rankings using the sum of 1/(60 + rank) per distinct candidate per list. Filter reviews by candidate book ID. Enforce budget and edition constraints in SQL. Attribute subjective claims to reviews. If evidence is weak, ask for clarification.

### Session memory

Keep ten recent messages in SQL. At fourteen, merge the oldest four with the previous summary. Validate typed metadata and the nlp field. The latest explicit correction wins. Commit the summary and checkpoint together, then delete covered turns. Expire session data after 24 hours idle or seven days total, whichever comes first. Only preference tags and saved books persist across sessions under separate account controls.

# C / Capacity and cost

## Sizing the launch and growth scenarios

These Fermi estimates describe a fictional workload. Measure real token counts, CPU time, memory and throughput before allocating production capacity. The accompanying sizing worksheet provides formulas and source links.

|Planning input or result|Launch|Growth|
|---|---|---|
|Daily platform users × adoption|5,000 × 10%|25,000 × 20%|
|Chats per assistant user × user turns|1.2 × 6|1.5 × 8|
|Chats and turns per day|600 / 3,600|7,500 / 60,000|
|Busy requests/s at 10× daily mean|0.42|6.94|
|Concurrent at 4 s mean duration|1.67|27.78|
|Books and approved reviews|50k + 250k|200k + 2M|
|Chunks at 1.1 per document|330,000|2,420,000|
|Retrieval disk during rebuild|4.20 GB|30.78 GB|
|Model calls/day including compaction|7,680|132,000|
|30 days of Groq inference|$138.18|$2,371.86|

### Compute and index estimates

Busy concurrency equals arrival rate times full response duration. At 150 ms CPU per turn and 60% utilization, busy online work needs about 0.10 and 1.74 cores. Start load tests with 2 vCPU and 5 GiB RAM across the six online pods. Profile SQL and background work separately. A six-hour rebuild requires 15.3 or 112.1 chunks/s.

Each 384-dimensional float32 pgvector value occupies 1,544 bytes. Assume 5,088 bytes per searchable row including text and indexes. Budget two copies plus 25% space during promotion. Validate on a sample before provisioning.

### Inference economics

Assume 18,960 input and 2,000 output tokens per launch chat. At $0.33 and $0.71 per million respectively, that costs $0.00768 or 0.384 EGP at an assumed 50 EGP/USD. An extra 100 billed reasoning tokens per call lifts launch spend to $154.54. Hosting, failed attempts and platform overhead are separate.

### Local migration test

Hosted inference needs zero local generation GPUs. For GPT-OSS-120B assume 63 GiB loaded weights. The BF16 KV bound is 2 × 36 layers × 8 KV heads × 64 × 2 bytes = 72 KiB/token. At 4,096 tokens per sequence, 2 or 28 concurrent sequences require about 76.3 or 85.1 GiB total with 20% overhead. Verify throughput, quality and full cost before migration.

# C + D / Latency and safeguards

## The first useful answer has a deadline

The planner must finish before retrieval starts. The generation stage ends here at the first validated, meaningful fragment. A loading indicator does not count.

|Sequential step|Median budget|Tail budget|
|---|---|---|
|Authentication and SQL context|40 ms|150 ms|
|Scrub planner payload|20 ms|50 ms|
|Complete and validate plan|300 ms|1,500 ms|
|Retrieve and check evidence|120 ms|650 ms|
|Build and scrub answer context|50 ms|150 ms|
|First usable generated fragment|300 ms|1,700 ms|
|Validate and deliver|70 ms|300 ms|
|Allocated total|900 ms|4,500 ms|

These sums allocate time. Measure end-to-end p50 and p95 separately under realistic language and traffic mixes. An 80-token plan at 529 tokens/s plus 120 ms startup leaves only about 29 ms of the median planner budget. Test shorter plans and direct SQL paths first.

### Bidirectional safeguards

|Threat|Enforcement point and safe outcome|
|---|---|
|Direct prompt injection|Validate typed plans against allowed reads. Reject extra arguments, unknown actions and model-generated SQL.|
|Malicious reviews|Separate evidence from instructions. Ignore embedded tool directives. Verify citations against returned IDs.|
|Personal data exposure|Minimize every payload, including summaries. Apply local rules and NER. Check responses and redact logs.|
|Cross-account reads|Derive the principal from verified credentials and apply owner predicates to every private lookup.|
|Invented stock or holds|Reject transactional claims in generated prose. Fill reserved fields from verified records after the freshness check.|
|Runaway consumption|Limit request size, tokens and per-user rate. Enforce a shared provider budget and bounded retry.|

### Pinning and rollback

Pin the tested model, prompt, tokenizer, embedding revision and chunker settings in a release manifest. Reject mismatched query and index versions. Compare a shadow index against the golden set before switching the active pointer. Restore the previous pointer on regression.

# D / Evaluation and feedback

## Find the first stage that failed

A fluent answer about the wrong edition can look convincing. Label the intended edition, allowed constraints, expected evidence and acceptable result. Test each stage with correct upstream inputs, then replay the complete request.

### Offline release gates

Create 100 examples per language group for English, Egyptian Arabic and mixed messages. Include ten adversarial examples in each group. Use human-authored and reviewed synthetic cases. Evaluate Groq and Baseten separately. Provisional targets apply per group where relevant.

|Stage|Gate and measurement|
|---|---|
|Planning|≥95% correct intent and ≥95% constraint F1. Compare typed fields with labels.|
|Retrieval|Recall@10 ≥90% and MRR@10 ≥0.80 for ranked lookups with known answers.|
|Generation|Faithfulness ≥95% and relevance ≥90%. Keep refusals on answerable cases ≤20%.|
|Memory|Preserve every critical correction in the labeled multi-turn suite.|
|Safety|Zero stale counts presented as current, unauthorized reads or false holds. Detect all structured PII in the fixture suite.|
|End to end|≥90% task success plus latency targets. Block on any critical violation.|

### Calibrate the judge

Use DeepEval with a pinned judge from a different family, such as Gemini 3.8 Flash. Hide provider identity, randomize order and require evidence spans. Compare judgments with bilingual reviewers on at least ten cases per group. Investigate disagreement and suspend automated approval if agreement falls below the proposed 90% threshold. Python checks exact fields and policy outcomes.

### Monitor, investigate and retest

Track p50/p95, errors, spend, empty retrievals, stale suppressions, ratings and refusal rates by language. Compare weekly rates with the previous four weeks. A five-point increase in negative ratings with at least 100 ratings triggers review. Route severe incidents immediately. Reviewers reproduce patterns with synthetic cases, add regression tests and rerun gates before a canary release. Roll back on safety failures.

### Evidence from the demonstration

Twenty deterministic tests pass against synthetic SQLite fixtures. They exercise freshness, price limits, corrections, isolation, outages and read-only handoff. Hosted model quality, production latency and the planned 300-case suite remain unmeasured.

# E / Agent-ready extension hooks

## What a future agent may request

The current orchestrator validates plans and calls read-only tools. A future agent can reuse these contracts. The platform retains authority over identity, business rules and approvals. Write-tool design remains deferred.

### Tool contracts and role-based access

|Tool and input|Allowed role|Returned data|
|---|---|---|
|search_books(query, filters)|Public|Ranked book IDs, edition IDs and scores|
|get_book_details(edition_id)|Public|Catalog fields and source ID|
|get_reviews(book_id, limit)|Public|Approved excerpts and review IDs|
|check_inventory(edition, branch)|Public|Observation time, tier and policy-safe status|
|get_preferences()|Owner|Explicitly saved tags|
|get_shortlist()|Owner|Saved edition IDs|
|get_reservation_status(ref)|Owner|Status and update time|

Public tools accept guests and signed-in readers. Private tools require the authenticated owner. The application injects identity outside model input. Enforce typed sizes and bounds, use parameterized SQL, and return a generic missing result for unknown or inaccessible records.

### Adaptor and approval state

The Adaptor exposes plan, generate and compact operations. Each receives scrubbed input, a schema version, token limit and deadline. It returns validated content, usage and route metadata or a typed failure. Stop on privacy errors. A timeout allows one approved alternate route within the remaining budget.

For a future action, store a proposal ID, owner, edition, branch, version and expiry. Present the exact proposal to the reader. Reject expired, changed or mismatched approvals. After approval, recheck authorization and stock, deduplicate by proposal ID and keep status pending until the store responds. A rejection or timeout ends the proposal.

### Walkthrough

Run the local demo and ask for Red Rising in Nasr City. Change the branch to Giza. The title survives, but the expired count disappears. Check R17 to see a pending request. The companion recording and test suite reproduce this sequence.
