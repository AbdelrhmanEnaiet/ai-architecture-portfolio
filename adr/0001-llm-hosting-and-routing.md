# ADR-0001: LLM hosting and routing
Status: Accepted design. Production qualification pending.
Date: 2026-10-22, updated 2026-12-25

## Context
Nerdawy needs an LLM layer that understands Arabic, English and messages that mix the two. It retrieves, compares and recommends books, and suggests next steps based on the catalog, the reader's request and the options available.

We assume no suitable frontier model is hosted inside Egypt. We can either call a model through an external API or host one ourselves and keep the data in the country.

P5 favors local hosting. P1 and P2 benefit from the stronger language quality available through external APIs, and P3 benefits from their availability and lower operating effort.

## Decision drivers
1. Cost at launch traffic, about 600 conversations a day (P3).
2. Latency: first useful output below 1 s median and 5 s p95 (P3).
3. PDPL compliance and minimal data leaving Egypt (P5).
4. Quality in Egyptian Arabic, English and mixed language (P1, P2).
5. 99.9% availability, including failover (P3).

## Options considered
### A. Locally hosted model
**Pros:**
1. Predictable cost: fixed hardware and operations, cheaper per conversation at high traffic.
2. No personal data crosses the border, so privacy does not depend on a perfect scrubber.

**Cons:**
1. High floor: GPUs are paid for before traffic justifies them. GPT-OSS-120B needs an estimated 76 GiB of GPU memory at launch load.
2. Load balancing, scaling and availability become our responsibility.
3. Requires a team experienced in model serving.

### B. Direct connection to one external API
**Pros:**
1. The provider SDK is quick to integrate and test.
2. The provider handles serving and scaling.
3. Payment per use, with no upfront cost and trackable cost per call.

**Cons:**
1. Cost grows with traffic and with each extra agent step.
2. A single third party is a single point of failure, with its own rate limits and behavior changes.
3. Requires a strong PII scrubber, transfer approval and zero-retention terms.
4. The workflow becomes tied to one vendor.

### C. External APIs through an adaptor layer
Everything in B applies except the vendor lock-in, plus:

**Pros:**
1. Nerdawy can change provider, or move to a local model, without rewriting the workflow.
2. Failover to a second host is possible, which supports P3.
3. Every external call passes through one place, where scrubbing and egress rules are enforced (P5).
4. Local hosting stays open for later without paying its floor now.

**Cons:**
1. An extra layer to build and maintain, with a little latency and one more component that can fail.
2. Provider features such as prompt caching and structured outputs differ, so the adaptor may limit them.
3. Each host still needs its own evaluation, and moving local still needs A's GPUs and team.

## Decision
We choose Option C. It keeps B's low launch cost, removes the dependency on one vendor and leaves A available later.

- **Model:** GPT-OSS-120B at low reasoning effort.
- **Hosts:** Groq as primary, Baseten as the candidate fallback. Both must qualify separately.
- **Privacy:** the PII Scrubber runs in Egypt on every payload. User IDs are removed, only reviewed endpoints are allowed, and egress is blocked if scrubbing fails.
- **Failover:** one bounded attempt on the alternate host for a transient failure before streaming starts. Never retry an unauthorized or unsanitized request, and never mix partial answers from two hosts.
- **Versions:** approved versions are pinned in the release manifest.

Using the same open-weight model on both hosts keeps prompts and behavior close, and the same weights can be hosted locally later.

## Consequences
**Positive:**
- No upfront GPU cost. Estimated launch inference is $138 per 30 days.
- An outage at one host does not stop Nerdawy.
- A later move to local hosting can keep the same model.

**Negative:**
- We build and maintain the adaptor.
- Both hosts must pass the same gates, which doubles evaluation runs.
- Some provider-specific features may be unavailable.

**Risks accepted:**
- A shared model means shared weaknesses. Two hosts protect against outages, not against model errors.
- The scrubber may miss some personal data, which would then reach a provider. Zero-retention terms and removed user IDs reduce the impact. See [ADR-0003](0003-pii-scrupper.md).
- Cost grows with traffic. The growth estimate is 0.527 EGP per conversation, above the launch budget.

**Sets:** P3's mean inference budget of 0.50 EGP per launch conversation. The baseline estimate is 0.384 EGP. See [sizing](../docs/Nerdawy-sizing.md).

## Revisit when
- The full cost of self-hosting falls below the API cost at equal quality and availability.
- Privacy rules or provider terms change.
- Latency repeatedly misses P3's targets.
- Either host fails a language gate in [ADR-0004](0004-valuation-method.md).
