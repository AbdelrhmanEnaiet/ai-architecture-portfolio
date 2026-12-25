# Nerdawy · Khaznet Kotob

**Abdelrhman Osama · AI Architecture Design · MLOps MENA Academy**

Nerdawy helps Egyptian readers find books and decide whether to travel to a store. A follow-up in Arabic can change the branch without repeating the title. The system checks the new branch independently and withholds counts that have expired.

## Capstone walkthrough

- [Architecture document, sections A–E](capstone/architecture-document.pdf) (8 pages)
- [Walkthrough slides](capstone/walkthrough-slides.pdf) (10 slides)
- [Watch the demo video on Google Drive](https://drive.google.com/file/d/1Ku7VawH1XXJRI3TKX8HC6cXIhS12u4Wa/view?usp=sharing) (3 min 20 s, captioned, silent, scripted run of the local chat interface), [download it from this repository](capstone/demo.mp4) or [read the walkthrough](capstone/walkthrough.txt)
- [Run the proof of concept](poc/README.md) and see [what changed in v2, with before and after results](poc/EXPERIMENTS.md)
- [Earlier terminal recording](capstone/demo-terminal.mp4), the one mentioned in the slides. It shows the first version of the demo
- [Architecture notes](docs/nerdawy-architecture.md), [governance pack](docs/governance-pack.md), [capacity calculations and sources](docs/Nerdawy-sizing.md)

## Run locally

From the repository root with Python 3.9+ in a UTF-8 terminal, run the following commands. No keys, packages or hosted services are required.

```bash
python -B -m unittest discover -s poc -v
python -B poc/nerdawy.py
```

Ask `Something like Red Rising in Nasr City under 500 EGP`, then `Actually, make it 300 EGP`, then `طب الجيزة؟`, then `R17`. Type `exit` to finish. For the chat interface, run `python -B poc/demo.py` and open http://127.0.0.1:8765 locally.

The runnable slice uses deterministic rules, tag overlap and synthetic SQLite data. Twenty tests cover the demonstrated behavior: the original ten, which the PDF and slides mention, plus ten added in v2. No AI model runs in the demo. Hosted models, embeddings, the 300-case evaluation protocol and Kubernetes deployment are design proposals. All provider approvals and business outcomes remain unverified.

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
