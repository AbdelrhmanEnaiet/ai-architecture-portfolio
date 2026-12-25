# Nerdawy | Capacity and cost worksheet
Section C · 25 December 2026 · Design estimates for a fictional Egyptian SME

**Decision.** Reuse the existing Kubernetes cluster and PostgreSQL. Start with local CPU embeddings and external generation. Test the launch workload and replay the growth workload before adding infrastructure. All business volumes, timings, resource demands and safety margins below are Fermi assumptions. None are production measurements.

## 1. Demand

| Input or result | Launch | Growth |
|---|---:|---:|
| Platform daily users × adoption | 5,000 × 10% | 25,000 × 20% |
| Conversations per assistant user | 1.2 | 1.5 |
| Conversations/day | 600 | 7,500 |
| User turns/conversation | 6 | 8 |
| Turns/day | 3,600 | 60,000 |
| Mean RPS = turns/day ÷ 86,400 | 0.0417 | 0.6944 |
| Busy interval RPS = mean × 10 | 0.417 | 6.944 |
| Mean concurrent requests at busy load, 4 s average duration | 1.67 | 27.78 |
| Stress test at twice busy load | 0.83 RPS | 13.89 RPS |

[Little’s law](https://docs.aws.amazon.com/lambda/latest/dg/lambda-concurrency.html) gives mean concurrency L = λW in a stable interval. W includes the entire streamed response. At 8 s, concurrency doubles. Measure full duration separately from first-token latency. The 10× multiplier approximates 40% of daily requests arriving in one hour (9.6×). Replace with observed busiest intervals.

## 2. Retrieval storage and ingestion

Use [multilingual E5 small](https://huggingface.co/intfloat/multilingual-e5-small) as a candidate pending Egyptian Arabic tests. Pin the evaluated revision and tokenizer for indexing and query encoding. Reserve space within 512 tokens for prefixes and special tokens. Use 480 content tokens with a 64-token overlap. For nonempty text with T tokens, fixed windows need 1 + ceil(max(0,T−480)/416) chunks. Paragraph-aware packing can change the count. Preserve review boundaries.

Assume 90% of documents need one chunk and 10% need two. Index existing descriptions and approved reviews. [pgvector](https://github.com/pgvector/pgvector#vector-type) float32 payload = 4d + 8 = 1,544 bytes at d = 384.

| Quantity | Launch | Growth |
|---|---:|---:|
| Books + reviews | 50k + 250k | 200k + 2M |
| Chunks at 1.1 per document | 330,000 | 2,420,000 |
| Vector payload only, decimal GB | 0.510 | 3.736 |
| One searchable copy, decimal GB | 1.68 | 12.31 |
| Two copies during rebuild plus 25% margin, GB | 4.20 | 30.78 |
| Minimum encoding rate for a 6 h rebuild | 15.3 chunks/s | 112.1 chunks/s |

One-copy estimate per row = 1,544 vector + 1,000 text and metadata + 1,544 vector index allowance + 1,000 lexical index and row overhead = 5,088 bytes. These are component estimates, not PostgreSQL guarantees. Reserve about 5 GB at launch or 32 GB at growth for retrieval data only. Budget WAL, backups, sort workspace and platform tables separately. Load a representative 10k-document sample, build both indexes, measure pg_total_relation_size and peak build disk consumption, then extrapolate. Profile memory with concurrent search and rebuild before setting database RAM.

## 3. CPU and memory

Busy cores = requests/s × CPU-seconds/request. Requested cores = busy cores ÷ target utilization. Assume 60% sustained utilization and one local query embedding per turn. The 4 s spent streaming must never be counted as 4 CPU-seconds.

| Mean CPU work per turn, illustrative | Launch cores requested | Growth cores requested |
|---|---:|---:|
| Backend 20 ms | 0.014 | 0.231 |
| Scrubber 2 passes × 25 ms | 0.035 | 0.579 |
| Query encoder 80 ms | 0.056 | 0.926 |
| Total 150 ms | 0.104 | 1.736 |

This is online variable demand only. Measure baseline load, compaction, SQL and indexing separately. At 80 ms per document chunk as a rough proxy, a 6 h full rebuild requires 2.04 or 14.94 cores at 60%. Batch benchmark real document lengths before choosing a worker count. Prefer off-peak execution or reuse unchanged embeddings if rebuilds are too expensive.

Start testing two replicas per online deployment for availability. Example CPU requests per pod are 250m backend, 250m scrubber and 500m encoder. Sum = 2 vCPU at launch. Trial RAM requests are 512 MiB, 1 GiB and 1 GiB respectively, totaling 5 GiB. These are test settings. Replace each with measured warm resident memory plus concurrent working buffers and 25% headroom. For example, 0.6 GiB warm + 0.2 GiB buffers gives 1 GiB. Recheck throughput with one pod unavailable.

[Kubernetes HPA](https://kubernetes.io/docs/concepts/workloads/autoscaling/horizontal-pod-autoscale/#algorithm-details) uses ceil(current replicas × current metric / target metric), subject to controller policies. Use in-flight requests for the I/O-bound backend and CPU for local inference. Bound scale by provider quotas and database connections.

## 4. Provider calls and operating budget

Count both user and assistant messages. With 10 recent messages and batches of 4, calls to compact a session of t completed turns = max(0, floor((2t−10)/4)). Assume no early compaction. A four-turn session uses zero, a fourteen-turn session uses four. Launch mix 80/20 gives six turns and 0.8 compactions. Growth mix 60/40 gives eight turns and 1.6 compactions. Tune on aggregate length histograms.

| Model operation | Input tokens | Output tokens |
|---|---:|---:|
| Planning per turn | 1,200 | 80 |
| Answer per turn | 1,800 | 220 |
| Compaction per batch | 1,200 | 250 |

Use GPT-OSS-120B at low reasoning effort through Groq for planning, answers and compaction. Qualify Baseten independently for fallback. Both routes require privacy approval, verified retention terms and the same language and reliability gates. Keep the judge in a different model family. [Provider price snapshot](https://openrouter.ai/openai/gpt-oss-120b) in USD per million input/output tokens: Groq 0.33/0.71 and Baseten 0.077/0.385. Verify direct contract rates. The baseline excludes additional reasoning tokens, retries, cache discounts and fees.

| Quantity | Launch | Growth |
|---|---:|---:|
| Calls/day = conversations × (2t + batches) | 7,680 | 132,000 |
| Input / output tokens per conversation | 18,960 / 2,000 | 25,920 / 2,800 |
| Busy RPM / total TPM at 10× average | 53 / 87k | 917 / 1.496M |
| Groq USD per conversation | 0.0076768 | 0.0105416 |
| Groq 30-day USD | 138.18 | 2,371.86 |
| Groq EGP/conversation at assumed 50 EGP/USD | 0.384 | 0.527 |
| Baseten 30-day USD if serving all calls | 40.14 | 691.61 |
| Groq 30-day USD with 100 extra billed reasoning tokens/call | 154.54 | 2,653.02 |

USD per conversation = (input × 0.33 + billed output × 0.71) / 1,000,000 on Groq. Proposed mean launch budget is 0.50 EGP per conversation including about 30% over baseline. Revisit at growth. Measure reasoning usage and failed calls per operation. The two providers are alternatives. Count both when a billed primary attempt is retried.

For a Fermi operating estimate assume internal monthly allocation rates of $20/vCPU, $3/GiB RAM and $0.10/GB disk. Launch online allocation = 2×20 + 5×3 + 5×0.10 = $55.50. Adding inference gives $193.68 per 30 days. This partial subtotal excludes SQL compute, background workers, observability, network, backups and platform overhead. Replace rates with cluster chargeback data. Avoid billing existing resources twice.

## 5. GPU and KV-cache comparison

No local generation GPU at launch. For an eventual local trial use [GPT-OSS-120B](https://huggingface.co/openai/gpt-oss-120b) with native MXFP4 expert support. Reserve an illustrative 63 GiB for weights and metadata, then measure the actual loaded footprint.

[Model configuration](https://huggingface.co/openai/gpt-oss-120b/blob/main/config.json) gives 36 layers, 8 KV heads and head dimension 64. A conservative BF16 cache bound ignoring sliding-window savings is 2 × 36 × 8 × 64 × 2 = 72 KiB per token. At 4,096 tokens per sequence, budget 288 MiB. Two sequences need 0.56 GiB and 28 need 7.88 GiB. Adding a provisional 20% runtime allowance to weights plus cache yields 76.3 and 85.1 GiB. Validate on target hardware under realistic concurrency.

For two GPUs running 720 hours each, Groq baseline savings imply ceilings of $0.096 and $1.65 per GPU-hour before other costs. Compare against the least expensive qualifying route before migration. Formula = (avoided spend − other local costs) / (720 × GPU count). Recompute after throughput testing. Growth needs about 2,431 generated tokens/s at busy load including compaction if distributed proportionally (7,500 × 2,800 × 10 / 86,400). Test prefill separately. GPU count depends on measured throughput at the latency target.

Replay identical catalog evidence and plans against hosted and local GPT-OSS-120B deployments. Require ≥95% faithfulness and ≥90% relevance separately for English, Egyptian Arabic and mixed queries. Compare schema validity, corrected constraints, refusal rate, summary fidelity, and end-to-end latency. Block any cross-user disclosure or false hold confirmation. Pilot compaction first only if it preserves corrections. Full migration requires passing every role and a lower all-in cost.

## 6. First-token feasibility

| Sequential stage | Median planning allowance, ms | Tail planning allowance, ms |
|---|---:|---:|
| Authentication and SQL context | 40 | 150 |
| Scrub planner payload | 20 | 50 |
| Planner through complete validated plan | 300 | 1,500 |
| Retrieval and freshness checks | 120 | 650 |
| Build and scrub answer payload | 50 | 150 |
| Provider to first usable answer fragment | 300 | 1,700 |
| Validate fragment and deliver | 70 | 300 |
| Total allocated | 900 | 4,500 |

Provider budgets include network. Summary calls run asynchronously through the same scrubber and adaptor. Stage sums are allocations, never measured percentiles. An 80-token plan in 300 ms requires at least 267 output tokens/s even before network and prefill. Benchmark this first. Shorten the plan or serve verified direct lookups locally if needed. Measure end-to-end p50 <1 s and p95 <5 s on the actual query mix. Count only meaningful validated output. Never skip privacy or freshness checks for latency.

**Planner screening estimate.** At the reported route speeds, 120 ms + 80/529 seconds gives 271 ms for Groq. Baseten gives 90 ms + 80/244 seconds or 418 ms. Extra reasoning and network overhead can exhaust the 300 ms allocation. Benchmark from Egypt before claiming the target. Measure fallback separately.
