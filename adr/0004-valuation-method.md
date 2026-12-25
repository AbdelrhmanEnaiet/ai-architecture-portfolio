# ADR-0004 · Evaluate individual stages and complete tasks

**Accepted design.** A judge alone cannot verify ownership, exact stock age or a PII detector. Use DeepEval for faithfulness and relevance, and Python for deterministic checks, retrieval, stage labels and policy outcomes.

Prepare 100 cases each in English, Egyptian Arabic and mixed language. Start each group with ten handwritten standard cases and ten adversarial cases. Add 80 reviewed synthetic examples. Use ten additional human-labeled examples per group to calibrate the judge. Keep judge calibration labels separate from scored test cases. Freeze data, prompt and model revisions per run. Compare providers on identical cases. Use a judge from another family, blind provider labels and randomize order. Ask bilingual reviewers to adjudicate disagreement. A different model family alone cannot eliminate judge bias.

Measure intent, constraint F1, Recall@10, MRR@10, memory correction, source support and end-to-end task success. Inject labeled upstream inputs for stage isolation. Apply [Section D gates](../docs/nerdawy-architecture.md) to each language and each host. Include negative controls for cross-user lookup, stale data and injected reviews. Human reviewers turn aggregate feedback patterns into new synthetic cases. Keep a fixed regression anchor across releases and review drift weekly.
