# Nerdawy governance pack

This capstone revision governs AI discovery, evidence selection and read-only access. Khaznet Kotob owns accounts, orders and reservation outcomes. See [ranked requirements](nerdawy-architecture.md) and [deployment view](../diagrams/C2-deployment.svg).

## Business measures

Measure trust through freshness violations and faithfulness, engagement through first useful response and abandonment, and usefulness through relevance and task success. Randomize exposure and compare confirmed reservations per eligible reader. Target 10% relative lift with no reduction in relevance. Segment by language and store tier.

## Principles

1. **P1.** Require grounded claims and current evidence. Display source age on acceptable stock reports. Withhold expired counts. Freshness and faithfulness have equal priority.
2. **P2.** Answer the request, explain uncertainty and offer a next step. Keep refusal on answerable cases at or below 20%.
3. **P3.** Aim for 99.9% full answers and first meaningful output below 1 s median and 5 s p95. Target a mean launch inference budget of 0.50 EGP per chat. Measure degraded responses separately.
4. **P4.** Rank for reader fit ahead of margin. Require explicit approval for user hold requests. Only the platform reports store acknowledgement. Campaigns and automated pre-booking are outside the launch assistant.
5. **P5.** Keep personal data in Egypt. Minimize context and scrub every external request. Remove user IDs. Delete compacted turns after commit. Delete summaries and session turns after 24 hours idle or seven days total, whichever comes first. Only saved books and explicit preference tags persist under account controls. Remove tags on withdrawal, deletion or policy expiry. Remove saved books on user removal or account deletion. The platform manages transactional history independently.

## Decisions and accountability

| ADR | Principle | Trade-off |
|---|---|---|
| [0001 Hosting](../adr/0001-llm-hosting-and-routing.md) | P1, P3, P5 | Lower launch cost with external dependency |
| [0002 Synchronization](../adr/0002-database-sync.md) | P1, P4 | Pending confirmation for uncertain stock |
| [0003 PII scrubbing](../adr/0003-pii-scrupper.md) | P1, P5 | Recall versus masking catalog names |
| [0004 Evaluation](../adr/0004-valuation-method.md) | P1–P5 | Extra bilingual review effort |
| [0005 Memory](../adr/0005-conversation-memory.md) | P2, P3, P5 | Summary drift and bounded retention |
| [0006 Deployment](../adr/0006-deployment.md) | P3, P5 | Shared resources require isolation |

## ARB and PDPL review before release

These are proposed controls for the fictional deployment. The responsible owner must attach evidence and a date. Reopen the review after a model, prompt, tool or data-source change.

- [ ] Privacy lead checks notice, purpose, applicable consent, data subject requests and retention against Egyptian Law 151/2020 and applicable regulations with counsel. Verify transfer permissions, vendor terms, zero retention, subprocessors and geographic scope separately for both hosts.
- [ ] Security lead checks role and owner enforcement, encrypted traffic and storage, secret rotation, logged fields, rate limits and default-deny egress.
- [ ] AI lead verifies independent per-language gates on both providers, judge calibration, artifact revisions and rollback.
- [ ] Operations verifies restore drills, expiry enforcement after restore, latency, failover and spend alerts.
- [ ] Product verifies refusal and escalation paths, explicit approvals and store confirmation. Escalate disputes to platform support.
