# Impact Graph

**Which products need review when sensor FT-12 changes?** Valve B20 is reachable through both a filler and a mixer. Valve B22 is reachable through the filler alone. Counting paths would inflate the product count. This tool counts distinct products and preserves both routes to B20 for inspection.

[Try the interactive demo](https://frederick-tharun.github.io/impact-graph/) or use [the standalone file](docs/index.html) by downloading the raw HTML and opening it in a browser. All demo data travels with the file. No account or API key is required.

## Walkthrough

1. Ask `Which products depend on FT-12?`
2. Select Valve B20. Inspect both paths and their source references.
3. Choose Documents to trace calibration and machine procedures. Export evidence saves the entire filtered set as JSON.
4. Switch to TS-41. Two machines feed two lines that produce three distinct products.

The app suggests review candidates. An engineer still decides whether a change affects compatibility or requires work. This independent demonstration uses 369 fictional records across 76 sensors and contains no employer or customer information.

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

The parser reads one source ID and one controlled sentence per line from [the fixture](data/records.txt). Each directed edge retains the original statement. A cycle-safe search enumerates simple paths. The browser uses a generated edge list and client-side traversal for offline use. Run `python graph.py` after editing the fixture or HTML template. The layout assumes the small example topology.

| Subject | Relation | Object |
| --- | --- | --- |
| Sensor | feeds | Machine |
| Machine | serves | Line |
| Line | produces | Product |
| Sensor or machine | requires | Document |

Questions use a constrained vocabulary. Specify one sensor ID and optionally machines, lines, products or documents. Without a recognized category the full downstream view appears. The tool does not interpret negation, reverse queries or arbitrary engineering questions.

## Retrieval experiment

Run `python generate.py` to recreate the data from four original sensors and 24 simulated cells. Run `python evaluate.py` for the table below. Regenerate the offline viewer with `python graph.py`.

We ask one question per sensor for each of four categories (machines, lines, products, documents). Expected sets come from separately parsed SQL joins over the same source facts. Four manually specified product cases provide an additional sanity check. Each graph result uses at most eight distinct records. The baseline uses the eight highest-scoring character TF-IDF matches, filtered by requested category. The missing-link experiment retains 332 randomly selected records (seed 118) and compares with the complete reference.

| Method | Macro precision | Macro recall | Exact set match |
| --- | ---: | ---: | ---: |
| Complete graph | 100% | 100% | 100% |
| TF-IDF top 8 | 28.55% | 37.17% | 22.70% |
| Graph missing 37 links | 93.42% | 84.54% | 74.34% |

An empty answer scores zero for precision and recall. All reference sets are nonempty. These 304 deterministic checks test consistency on a known schema. They cannot establish accuracy on unseen factory documents. The graph has explicit links while TF-IDF only ranks individual sentences. No embedding or LLM benchmark is implied.

## Optional integrations

**Neo4j** — Use a fresh, dedicated demo database. Set NEO4J_URI, NEO4J_USER and NEO4J_PASSWORD in your shell. Run `python graph.py --sync` once before starting the API. Cypher merges demo nodes and edges, then the API follows up to three hops. Sync is additive. Rebuild in a fresh database if links change. The static viewer remains independent of the database.

**Local LLM** — With Ollama running locally and llama3.2 downloaded, run `python graph.py --ollama`. Set MODEL to change the model. The script compares JSON triples against the controlled parser and prints disagreements for human review. Model output never silently changes the graph.

## Scope

The source documents are short synthetic statements. This version does not ingest arbitrary PDFs, implement a certified digital twin or connect to live machinery. Keep the development API local. Before a pilot, test on reviewed historical changes with versioned documents and measure missing dependencies.
