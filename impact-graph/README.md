# Impact Graph

**Which products need review when sensor FT-12 changes?** Valve B20 is reachable through both a filler and a mixer. Valve B22 is reachable through the filler alone. Counting paths would inflate the product count. This tool counts distinct products and preserves both routes to B20 for inspection.

[Open the standalone file](docs/index.html) by downloading the raw HTML and opening it in a browser. All demo data travels with the file. No account or API key is required.

## Walkthrough

1. Ask `Which products depend on FT-12?`
2. Select Valve B20. Inspect both paths and their source references.
3. Choose Documents to trace calibration and machine procedures. Export evidence saves the entire filtered set as JSON.
4. Switch to TS-41. Two machines feed two lines that produce three distinct products.

The app suggests review candidates. An engineer still decides whether a change affects compatibility or requires work. This independent demonstration uses 27 fictional records and contains no employer or customer information.

## Run locally

From the impact-graph directory in VS Code, using Python 3.12 on macOS or Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python graph.py
python -m unittest -v
python evaluate.py
python -m uvicorn app:app --reload
```

Open [the viewer](http://127.0.0.1:8000/) or [interactive API docs](http://127.0.0.1:8000/api/docs). Try [the product query](http://127.0.0.1:8000/api/ask?q=FT-12%20products).

## How it works

The parser reads one source ID and one controlled sentence per line from [the fixture](data/records.txt). Each directed edge retains the original statement. A cycle-safe search enumerates simple paths. The browser uses a generated snapshot for offline use. Run `python graph.py` after editing the fixture or HTML template. The layout assumes the small example topology.

| Subject | Relation | Object |
| --- | --- | --- |
| Sensor | feeds | Machine |
| Machine | serves | Line |
| Line | produces | Product |
| Sensor or machine | requires | Document |

Questions use a constrained vocabulary. Specify one sensor ID and optionally machines, lines, products or documents. Without a recognized category the full downstream view appears. The tool does not interpret negation, reverse queries or arbitrary engineering questions.

## Retrieval experiment

Four hand-labelled product questions, with a maximum of eight records per query. Compare downstream traversal with cosine similarity on character TF-IDF vectors of individual sentences. Score the distinct product statements among returned records. The lexical baseline retrieves every product statement, including unrelated ones.

| Retrieval | Mean precision | Mean recall |
| --- | ---: | ---: |
| TF-IDF top 8 | 0.50 | 1.00 |
| Graph traversal | 1.00 | 1.00 |

This tiny test demonstrates how known links narrow a review list. It measures neither real factory outcomes nor general performance against embedding-based RAG. The graph benefits from predefined relations. Missing or stale links can hide relevant products.

## Optional integrations

**Neo4j** — Use a fresh, dedicated demo database. Set NEO4J_URI, NEO4J_USER and NEO4J_PASSWORD in your shell. Run `python graph.py --sync` once before starting the API. Cypher merges demo nodes and edges, then the API follows up to three hops. Sync is additive. Rebuild in a fresh database if links change. The static viewer remains independent of the database.

**Local LLM** — With Ollama running locally and llama3.2 downloaded, run `python graph.py --ollama`. Set MODEL to change the model. The script compares JSON triples against the controlled parser and prints disagreements for human review. Model output never silently changes the graph.

## Scope

The source documents are short synthetic statements. This version does not ingest arbitrary PDFs, implement a certified digital twin or connect to live machinery. Keep the development API local. Before a pilot, test on reviewed historical changes with versioned documents and measure missing dependencies.
