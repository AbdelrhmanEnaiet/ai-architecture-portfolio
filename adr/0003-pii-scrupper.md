# ADR-0003 · Local protection of personal information

**Accepted design.** Apply local CPU rules for phone numbers, national IDs, payment data and email, then named entity recognition for people and addresses. Use catalog context to preserve authors and titles. An author match alone never overrides an explicit personal disclosure. Regex alone misses names. A generative redactor adds cost and variability.

The same controls protect planning, generation, summary updates and retries. Substitute location IDs locally for precise addresses. Block ambiguous high-risk payloads and do not log raw prompts. Require 100% structured recall on labeled tests and p95 ≤50 ms per pass. Establish free-form recall and false masking baselines for each language group before release. Revisit after catalog changes or a privacy incident.
