# Nerdawy | Local demo
Run from poc/ with Python 3.9+ in a UTF-8 terminal. No packages, keys or network required.

    python nerdawy.py
    python -m unittest -v

## Demo sequence
1. Try `Red Rising in Nasr City?` for a four-minute-old stock report.
2. Ask `طب الجيزة؟` to reuse the title. Giza's seven-minute-old count is withheld.
3. Try `Red Rising في الدقي` and `Red Rising في المعادي` to compare daily and phone-only stores.
4. Ask `Similar to Red Rising in Nasr City?`. Dune shares a political theme but the branch reported zero copies.
5. Enter `احجز Dune` to see the app handoff. Enter `R17` for a separate pre-existing pending request.
6. Enter `exit` and run the tests.

## Scope
Synthetic inventory at a fixed instant. In-memory SQLite stores stock, requests and the last resolved title per session. English and Egyptian Arabic keywords approximate intent. Shared tags simulate retrieval. Templates simulate generation. Only the listed titles and branches are supported. Unknown phrasing may be misclassified. Restart to clear context. Session identity is a fixture. No external model, real authentication, live sync or reservation writes. The tests cover behavior on fixtures only.

## Proposed production flow
The C3 files in diagrams/ show the target architecture. Ingest catalog descriptions and reviews into the Retrieval Index. Keep inventory in the platform Database. The Nerdawy Agent uses a restricted read interface and binds each lookup to the authenticated session. Resolve edition and branch before reporting stock. Re-evaluate the source timestamp at rendering time. Exclude stock claims from generated prose and insert only policy-approved fields. A reservation request via the App Backend remains pending until the store acknowledges the hold. Timestamp order resolves contention inside the batch only.

## Optional browser interface

Run `python -B demo.py` from this directory and open http://127.0.0.1:8765. The local server shares one simulated reader across tabs. Stop it with Ctrl+C. Keep it on loopback. Each answer shows a plain-language status next to its code, such as Stock update expired for STALE. The Run tests button invokes the same suite as the terminal. Only use synthetic inputs.
