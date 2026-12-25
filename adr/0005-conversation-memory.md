# ADR-0005 — Hybrid conversation memory

**Accepted design · 25 December 2026 · Nerdawy**

## Decision

Keep the most recent N messages verbatim. When M older messages accumulate, send the previous summary and those M messages, in order, to the compaction model. Produce a replacement JSON object containing typed metadata and a free-text `nlp` field. The planner receives the last committed summary, all later messages and the new request exactly once. A single inference enriches the query and extracts a structured plan.

## Example after a correction

The reader initially set a 500 EGP budget, then raised it to 700. They liked the ideological conflict in Red Rising. They only want to collect the book in Nasr City this time.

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

The latest explicit user correction wins. Clear superseded information from both fields. Preserve unrelated facts. Metadata governs hard filters when prose conflicts. A suggestion from Nerdawy is never evidence of user preference. Do not carry stock, prices or hold status forward as current facts. A budget is a user constraint, distinct from a store price. Keep session constraints separate from durable preferences.

## Proposed implementation

Start with N = 10 and M = 4 messages. At message 14 summarize 1–4. At 18 combine that summary with 5–8. Tune against correction accuracy and latency. Start with a 2,000-token window and 500-token summary. Trigger early compaction if needed. If reliable context cannot fit, ask for clarification before applying uncertain constraints.

Store active turns in short-lived SQL storage in Egypt, scoped to authenticated owner and conversation. Keep a summary, version, last compacted message ID and update time. Delete the summary and remaining turns at 24 hours of inactivity or seven days from creation, whichever comes first. Only saved preference tags and shortlisted books persist across sessions. Send only scrubbed, minimized inputs through the Adaptor Layer, including compaction calls.

A background worker reads a contiguous prefix after the checkpoint. Validate the response against a typed schema. Atomically advance the summary and checkpoint only if the previous version still matches. On a race, reload and recompute. On failure, retain the previous summary and uncovered messages for retry. Delete covered messages after a successful commit. Never silently skip a turn.

## Trade-offs and checks

Full replay grows with the conversation. Prose alone can lose hard constraints. Metadata alone loses nuance. Hybrid memory adds inference cost and can accumulate errors. Test budget corrections, explicit removals, language switches, stale stock references, concurrent workers and failed writes before release. The bundled demo implements only last-title continuity.
