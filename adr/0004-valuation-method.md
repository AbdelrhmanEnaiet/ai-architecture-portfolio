# ADR-0004: Evaluation method
Status: Accepted design
Date: 2026-10-22, updated 2026-12-25

## Context
P1, P2 and [ADR-0003](0003-pii-scrupper.md) set measurable targets: faithfulness of at least 95%, relevance of at least 90% with refusals on answerable cases at or below 20%, and PII recall. [ADR-0001](0001-llm-hosting-and-routing.md) requires both hosts to pass the same gates. We need to measure all of this in English, Egyptian Arabic and mixed language.

A fluent answer about the wrong edition can look convincing, so a final score alone does not show which stage failed. The judge is an external model, so the test data must not contain real user data, or the evaluation itself would break P5.

## Decision drivers
1. Covers faithfulness, relevance, retrieval, PII and policy outcomes (P1, P2, P5).
2. Works in all three language groups.
3. No real user data reaches an external judge (P5).
4. Shows which stage failed.
5. Effort to build and maintain, using standard metrics where possible.

## Options considered
### A. Pure Python
**Pros:**
1. Full control over every metric, including scrubber recall and false masking.
2. No framework dependency.

**Cons:**
1. Faithfulness and relevance still need a judge model, which we would wire up and validate ourselves.
2. More code to build and maintain.

### B. DeepEval only
**Pros:**
1. Ready-made faithfulness and answer relevancy metrics.
2. The judge model is configurable.

**Cons:**
1. A judge cannot verify ownership, exact stock age or scrubber recall.
2. Its PII leakage metric checks the model's output, not our scrubber against labeled data.

### C. DeepEval plus Python
**Pros:**
1. Standard metrics for judgments, exact checks for facts.
2. Each stage can be tested with known correct inputs.

**Cons:**
1. Two evaluation paths to maintain.

## Decision
We choose Option C: DeepEval for faithfulness and relevance, and Python for deterministic checks, retrieval, stage labels, PII and policy outcomes.

**Dataset, per language group:**

| Cases | Source |
|---|---|
| 10 standard | Written by hand |
| 10 adversarial | Written by hand, such as prompt injection and requests for other readers' data |
| 80 standard | Synthetic, reviewed by people |
| 10 extra for calibration | Labeled by hand, kept separate from the 100 scored cases |

- PII examples use fake names, numbers and IDs.
- Human reviewers turn patterns in aggregate feedback into new synthetic cases. Real conversations are not copied into the set.
- A fixed set of regression cases is kept across releases.

**Judge:**
- Comes from a different model family than the model under test.
- Provider names are hidden and the order is randomized.
- It is compared with bilingual reviewers on the calibration cases, and reviewers settle disagreements.

**Runs:** data, prompt and model versions are frozen per run. Both hosts get identical cases. Measures include intent, constraint F1, Recall@10, MRR@10, memory corrections, source support and end-to-end task success.

## Consequences
**Positive:**
- Failures can be traced to a stage.
- External judges never see real user data.
- Weaknesses in one language group show up instead of being averaged away.

**Negative:**
- Two evaluation paths to maintain.
- Review takes time and needs people fluent in Egyptian Arabic.

**Risks accepted:**
- Synthetic cases may not match how real readers write. Feedback patterns narrow this gap over time.
- With 100 cases per group, one failure moves a score by a full point, so results near a target are only roughly measured.
- Ten calibration cases per group give only a coarse check of the judge.
- A different model family reduces judge bias but cannot remove it.

**Sets:** the release gates in [Section D](../docs/nerdawy-architecture.md), applied to each language group and each host.

## Revisit when
- Real usage shows patterns the dataset misses.
- Scores sit close to a target, so a larger group is needed to judge.
- The judge's agreement with human labels drops.
- DeepEval adds a metric that fits the scrubber evaluation.
