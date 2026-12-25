# What changed in v2, with evidence

Base commit: `dcc2553` on `capstone/nerdawy-final`. Ten regression checks were written first and run against that code, then again after the change. All data is synthetic and no AI model is involved.

    python -B -m unittest discover -s poc -v

| Run | Original 10 checks | New 10 checks |
|---|---|---|
| Before | 10 passed | 3 passed, 5 failed, 2 errors |
| After | 10 passed | 10 passed |

The two errors came from checks that need a price column and an outage switch, which the earlier code did not have.

| Question | Before | After |
|---|---|---|
| "What about Foundation in Nasr City?" after asking about Red Rising | Answered about Red Rising | Says Foundation is not in the catalogue |
| "Red Rising in Nasr City under 100 EGP?" | Ignored the limit | Leaves out the 350 EGP offer. "Under 350" excludes it and "at most 350" allows it |
| "Can I get something like Red Rising in Nasr City?" | Treated as a stock question about Red Rising | Same search as "Similar to Red Rising in Nasr City?" |
| R17 when the store has rejected it | Still said it was waiting | Shows the real status, to its owner only |

## Status of the v2 plan

| Part | Status |
|---|---|
| Title changes, price limits, corrections, paraphrases, request status | Implemented and tested with local rules |
| Freshness limits, outage handling, app handoff | Implemented and tested on fixed synthetic data |
| Chat interface with a decision panel | Implemented |
| Discovery | Simulated with shared theme tags |
| Live model, PII Scrubber and Adaptor | Planned. Not run |
| BM25 and E5 search | Planned |
| Rolling summaries and session expiry | Planned. The demo keeps the current book, branch and price limit |
| 30-case evaluation, release gate and controlled comparisons | Planned. Every quality and latency target is INCOMPLETE |

## Known limits

- The rules recognize a fixed vocabulary. A phrase they do not know may be reported as a title that is not in the catalogue.
- Adding unknown words next to a known title does not change the match, so a sequel could be read as the first book.
- The time shown in the panel measures local rules, not a model.
