# Nerdawy · Khaznet Kotob

**Abdelrhman Osama · AI Architecture Design · MLOps MENA Academy**

Nerdawy helps Egyptian readers find books and decide whether to travel to a store. A follow-up in Arabic can change the branch without repeating the title. The system checks the new branch independently and withholds counts that have expired.

## Capstone walkthrough

- [Architecture document, sections A–E](capstone/architecture-document.pdf) (8 pages)
- [Walkthrough slides](capstone/walkthrough-slides.pdf) (10 slides)
- [Watch or download the captioned demo](capstone/demo.mp4) (3 min 20 s, silent, scripted run of the local browser interface) and [read the walkthrough](capstone/walkthrough.txt)
- [Terminal version of the same walkthrough](capstone/demo-terminal.mp4) (3 min 20 s, silent), the recording mentioned in the slides
- [Run the proof of concept](poc/README.md)
- [Architecture notes](docs/nerdawy-architecture.md), [governance pack](docs/governance-pack.md), [capacity calculations and sources](docs/Nerdawy-sizing.md)

## Run locally

From the repository root with Python 3.9+ in a UTF-8 terminal, run the following commands. No keys, packages or hosted services are required.

```bash
python -B -m unittest discover -s poc -v
python -B poc/nerdawy.py
```

Ask `Red Rising in Nasr City?`, then `طب الجيزة؟`, then `R17`. Type `exit` to finish. For the optional browser interface, run `python -B poc/demo.py` and open http://127.0.0.1:8765 locally.

The runnable slice uses deterministic rules, tag overlap and synthetic SQLite data. Ten tests cover the demonstrated behavior. Hosted models, embeddings, the 300-case evaluation protocol and Kubernetes deployment are design proposals. All provider approvals and business outcomes remain unverified.

## Architecture views

| View | Preview | Vector | Editable |
|---|---|---|---|
| C1 System context | [PNG](diagrams/C1-context.png) | [SVG](diagrams/C1-context.svg) | [Draw.io](diagrams/C1-context.drawio) |
| C2 Service deployment | [PNG](diagrams/C2-deployment.png) | [SVG](diagrams/C2-deployment.svg) | [Draw.io](diagrams/C2-deployment.drawio) |
| C3 Dual path | [PNG](diagrams/C3-dual-path.png) | [SVG](diagrams/C3-dual-path.svg) | [Draw.io](diagrams/C3-dual-path.drawio) |

![Offline ingestion, online inference and memory compaction](diagrams/C3-dual-path.png)

## Architecture decision records

| Record | Accepted design |
|---|---|
| [0001](adr/0001-llm-hosting-and-routing.md) | Provider adaptor and fallback |
| [0002](adr/0002-database-sync.md) | Tiered sync and store-confirmed holds |
| [0003](adr/0003-pii-scrupper.md) | Local PII controls |
| [0004](adr/0004-valuation-method.md) | Stage-level evaluation and release gates |
| [0005](adr/0005-conversation-memory.md) | Selective memory and rolling summaries |
| [0006](adr/0006-deployment.md) | Existing Kubernetes and SQL infrastructure |
