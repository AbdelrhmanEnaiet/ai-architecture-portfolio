# ADR-0003: PII scrubbing method
Status: Accepted design
Date: 2026-10-22, updated 2026-12-25

## Context
[ADR-0001](0001-llm-hosting-and-routing.md) sends live conversations to external model hosts. P5 requires that whatever leaves Egypt is scrubbed and carries no user IDs. Readers type personal details freely: names, phone numbers, addresses and national ID numbers, in Egyptian Arabic, English or both in one message.

The scrubber runs before every external call, so it sits on P3's latency path. It must also run inside Egypt, or it defeats its own purpose. Our domain adds a twist: book conversations are full of person names, such as authors and characters, that must not be masked, or answers lose meaning and break P1 and P2.

## Decision drivers
1. PII recall across Egyptian Arabic, English and mixed messages (P5).
2. Added latency per request (P3).
3. Cost, and whether GPUs are needed (P3).
4. False positives: masking authors, titles or characters harms answers (P1, P2).
5. Runs fully inside Egypt (P5).

## Options considered
### A. Regex and rules
**Pros:**
1. Near-instant and cheap on CPU.
2. Deterministic and auditable.
3. Suited to structured PII: Egyptian mobile numbers, 14-digit national IDs, emails and card numbers.

**Cons:**
1. Misses names and free-form addresses.
2. Blind to context.

### B. Self-hosted NER model
**Pros:**
1. Detects names and locations, not just patterns.
2. Runs on CPU.

**Cons:**
1. Expected to be weaker on Egyptian dialect and mixed messages than on English.
2. Cannot tell a reader's name from an author's name, so it masks book content.
3. Needs labeled data to tune.

### C. Small local LLM
**Pros:**
1. Best context understanding: separates "my name is Ahmed" from "books by Naguib Mahfouz".
2. Expected to handle mixed messages better than NER.

**Cons:**
1. Likely needs GPUs in Egypt, bringing back the hardware floor ADR-0001 avoided.
2. Adds latency that threatens P3.
3. Output varies, and it may change the reader's text beyond masking.

### D. Layered: rules, then NER, with catalog context
**Pros:**
1. Rules catch structured PII deterministically, and NER catches names and places.
2. Our own catalog of authors, titles and characters reduces false positives on book content.
3. CPU-only and inside Egypt.

**Cons:**
1. Two components plus catalog data to maintain and keep in sync.
2. Still weakest on free-form PII in mixed messages.

## Decision
We choose Option D. It covers both structured and free-form PII on CPU inside Egypt (P5) with low added latency (P3), and the catalog protects answer quality (P1, P2). Option C was rejected for its GPU cost, latency and variability.

- The same controls cover planning, generation, summary updates and retries.
- An author match alone never overrides an explicit personal disclosure. "My name is" followed by an author's name is still masked.
- Precise addresses are replaced locally with location IDs.
- Ambiguous high-risk payloads are blocked, and raw prompts are never logged.
- If the scrubber is unavailable, nothing is sent outside.

## Consequences
**Positive:**
- No GPUs needed.
- Structured PII removal is deterministic and can be audited.
- Book names survive scrubbing, so answers stay grounded.

**Negative:**
- We maintain the rules, the NER model and the catalog sync.
- We need a labeled PII test set for each language group.
- Failing closed means a scrubber outage limits Nerdawy to verified local lookups.

**Risks accepted:**
- Some free-form PII, especially in mixed messages, may reach a provider. Zero-retention terms, removed user IDs and minimized payloads reduce the impact.

**Sets:** scrubber latency of at most 50 ms at p95 per pass, and 100% recall on structured PII in labeled tests. Baselines for free-form recall and false masking are set for each language group before release.

## Revisit when
- Recall falls below target, or a privacy incident occurs.
- The catalog changes significantly.
- A small model runs fast enough on CPU to replace NER.
- PDPL guidance requires stronger anonymization.
- ADR-0001 moves to local hosting.
