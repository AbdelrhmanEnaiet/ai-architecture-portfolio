# Nerdawy | Local demo
Run from poc/ with Python 3.9+ in a UTF-8 terminal. No packages, keys or network required.

    python nerdawy.py
    python -m unittest -v

## Demo sequence
1. `Can I get something like Red Rising in Nasr City under 500 EGP?` finds two books that share a theme. One has sold out.
2. `Actually, make it 300 EGP` keeps the book and branch. Dune costs 450 EGP and drops out.
3. `طب الجيزة؟` keeps the title and checks Giza. Its seven-minute-old count is withheld.
4. `Do you have Foundation in Nasr City?` is not in the catalogue, and the reply says so.
5. `Red Rising في الدقي بكام؟` answers from a daily file, with its age.
6. `احجزلي Red Rising` hands off to the app. `R17` shows a separate request that already existed.
7. Enter `exit` and run the tests. See [EXPERIMENTS.md](EXPERIMENTS.md) for results and limits.

## Scope
Synthetic inventory at a fixed instant. In-memory SQLite stores stock, prices, requests and the current book, branch and price limit per session. English and Egyptian Arabic keywords approximate intent. Shared tags simulate retrieval. Templates simulate generation. Only the listed titles and branches are supported. Unknown phrasing may be misclassified. Restart to clear context. Session identity is a fixture. No external model, real authentication, live sync or reservation writes. The tests cover behavior on fixtures only.

## Proposed production flow
The C3 files in diagrams/ show the target architecture. Ingest catalog descriptions and reviews into the Retrieval Index. Keep inventory in the platform Database. The Nerdawy Agent uses a restricted read interface and binds each lookup to the authenticated session. Resolve edition and branch before reporting stock. Re-evaluate the source timestamp at rendering time. Exclude stock claims from generated prose and insert only policy-approved fields. A reservation request via the App Backend remains pending until the store acknowledges the hold. Timestamp order resolves contention inside the batch only.

## Chat interface

Run `python -B demo.py` from this directory and open http://127.0.0.1:8765. The local server shares one simulated reader across tabs. Stop it with Ctrl+C. Keep it on loopback. The panel beside the chat shows what was understood, which records were used and how old they are. A switch simulates a store data outage. Replies appear after a short fixed pause, and the panel shows the real computing time. Only use synthetic inputs.
