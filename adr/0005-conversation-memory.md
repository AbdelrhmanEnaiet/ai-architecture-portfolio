# ADR-0005: Hybrid conversation memory
Status: Accepted design
Date: 2026-12-25

## Context
Readers change their minds during a conversation. They raise a budget, switch branches or ask "What about Giza?" without repeating the title. Nerdawy must carry the right details forward and drop the ones that no longer apply (P2).

Every token kept is also sent to a model, which adds cost and latency (P3). Conversations contain personal data, so what is stored must be short-lived and stay in Egypt (P5). Stock and prices expire, so they must never be remembered as current facts (P1).

## Decision drivers
1. The latest correction always wins, especially for hard limits such as budget and area (P2).
2. Bounded tokens per turn as a conversation grows (P3).
3. Minimal retention, inside Egypt (P5).
4. Reading preferences survive, not only filters (P2).

## Options considered
### A. Replay the full conversation
**Pros:**
1. Nothing is lost, and there is no summary to get wrong.

**Cons:**
1. Cost and latency grow with every turn.
2. The most personal data is stored and sent.
3. Old and corrected limits sit side by side, and the model must work out which applies.

### B. Prose summary
**Pros:**
1. Compact, and keeps tone and nuance.

**Cons:**
1. Hard limits can be blurred or dropped.
2. A budget in prose cannot be reliably applied as a SQL filter.

### C. Typed fields only
**Pros:**
1. Exact, easy to validate and directly usable as filters.

**Cons:**
1. Loses nuance, such as why the reader liked a book.

### D. Hybrid: recent messages plus a summary with typed fields and prose
**Pros:**
1. Exact limits in typed fields and nuance in prose.
2. Bounded size, with recent turns kept word for word.

**Cons:**
1. Extra model calls to compact older messages.
2. Errors can build up across repeated summaries.

## Decision
We choose Option D. It is the only option that keeps limits exact, keeps nuance and bounds the size of each request.

Keep the ten most recent messages verbatim. When four older messages have accumulated, send them with the previous summary to the compaction model, which returns a replacement summary. At message 14 it covers messages 1–4, and at message 18 it adds messages 5–8. The planner receives the last summary, all later messages and the new request exactly once.

**Example after a correction.** The reader set a 500 EGP budget, then raised it to 700. They liked the ideological conflict in Red Rising and only want to collect the book in Nasr City.

```json
{
  "metadata": {
    "intent": "book_recommendation",
    "references": ["Red Rising"],
    "include": ["political intrigue"],
    "exclude": [],
    "max_price_egp": 700,
    "pickup_area": "Nasr City",
    "pickup_required": true
  },
  "nlp": "The reader enjoyed seeing characters with competing political beliefs confront the consequences of their choices."
}
```

**Content rules:**
- The latest explicit correction wins, and the old value is cleared from both parts. Unrelated facts are preserved.
- Typed fields decide hard filters if the prose conflicts.
- A suggestion from Nerdawy is never evidence of what the reader prefers.
- Stock, prices and hold status are never carried forward. A reader's budget is a limit, not a store price.

**Storage and retention:**
- Active turns and the summary live in short-lived SQL storage in Egypt, scoped to the authenticated owner and conversation.
- Covered messages are deleted once the new summary is committed.
- Everything left is deleted after 24 hours idle or seven days in total, whichever comes first.
- Only saved books and explicit preference tags persist across sessions.
- Compaction calls go through the PII Scrubber and the Adaptor Layer like any other call.

**Processing:** a background worker validates the summary against a schema, then saves it and its checkpoint together, only if the previous version still matches. On a race it reloads and recomputes. On failure it keeps the old summary and the uncovered messages for a retry. A turn is never silently skipped.

**Limits to start with:** a 2,000-token window and a 500-token summary, compacting early if needed. If reliable context cannot fit, Nerdawy asks before applying an uncertain limit.

SQL already runs in the platform and is enough for this load, so Redis is deferred.

## Consequences
**Positive:**
- Request size stays bounded, and corrections apply as exact filters.
- Full transcripts are not kept.

**Negative:**
- Compaction adds calls, an estimated 0.8 per launch conversation.
- A worker, a schema and version checks to maintain.

**Risks accepted:**
- A summary can lose or distort a detail. Tests cover budget corrections, removals, language switches, stale stock references, concurrent workers and failed writes.
- The bundled demo keeps only the current book, branch and price limit. Summaries and expiry are untested in code.

**Sets:** P5's session limits of 24 hours idle and seven days in total.

## Revisit when
- Corrections are lost in the multi-turn tests.
- Compaction cost or delay becomes significant.
- SQL session reads miss their latency budget, which would reopen the Redis question.
