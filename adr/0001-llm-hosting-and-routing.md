# ADR-0001 · Hosting and routing

**Accepted design. Production qualification pending.**

A bilingual discovery service needs predictable latency at low launch traffic. Self-hosting gives control but incurs a fixed GPU cost. A direct vendor SDK couples the workflow to one provider.

Use a shared Adaptor Layer with GPT-OSS-120B at low reasoning effort on Groq, with Baseten as the candidate second host. Call the PII Scrubber on each payload in Egypt, remove identifiers, allow only reviewed endpoints and block egress on failure. Pin approved versions in the release manifest. Use a single bounded alternate attempt for a transient pre-stream failure. Never retry an unauthorized or unsanitized request. Do not mix partial answers from different hosts.

Sharing a model simplifies prompts while retaining correlated model failures. Evaluate each endpoint separately and compare billing. The model budget is 0.50 EGP mean per launch conversation. Revisit on privacy changes, repeated latency misses or lower all-in self-hosted cost at equivalent quality and availability. See [sizing](../docs/Nerdawy-sizing.md).
