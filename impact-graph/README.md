# Impact Graph · Industrial Knowledge Graph for Semiconductor Change Impact Analysis

**A temperature sensor needs replacement. Which scheduled wafer lots should an engineer review?** In this simulated automotive MEMS fab, TS-41 supplies two furnaces on different production lines. Three scheduled lots connect those lines to two accelerometer models and a gyroscope.

[Try the live viewer](https://frederick-tharun.github.io/impact-graph/) or download [the standalone HTML](docs/index.html). The scenario is inspired by the semiconductor industry. It is an independent demonstration with no Bosch affiliation or proprietary data.

## Walkthrough

Choose a scenario and a sensor. Each suggested question runs immediately and displays the linked items above the graph. The four scenarios change the starting view and prompts. They use the same synthetic schedule.

1. Ask `Which wafer batches depend on TS-41?` to find W-1014, W-1015 and W-1016.
2. Select W-1016 in the reverse lookup. Switch between FT-12, TS-41 and TS-42 to inspect contributing tools.
3. Choose FT-12, then Products and Gyroscope B20. Both the coater and furnace routes reach the same lot. The product counts once while the evidence preserves both paths.
4. Choose Documents to review procedures. Export evidence saves the entire active category for the selected sensor as JSON.

The 440 synthetic statements describe a static schedule, not manufacturing history. A link identifies a candidate for review. Determining actual exposure would require timestamps, tool logs and approved change windows.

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
| Line | schedules | Wafer lot |
| Wafer lot | produces | MEMS product |
| Sensor or machine | requires | Document |

Questions use a constrained vocabulary. Specify one sensor ID and optionally tools, lines, lots, products or documents. Without a recognized category the full downstream view appears. The tool does not interpret negation, reverse queries or arbitrary engineering questions.

## Retrieval experiment

Run `python generate.py` to recreate the data from four original sensors and 24 simulated cells. Run `python evaluate.py` for the table below. Regenerate the offline viewer with `python graph.py`.

We ask one question per sensor for each of five categories (tools, lines, lots, products, documents). Expected sets come from separately parsed SQL joins over the same source facts. Four manually specified product cases provide an additional sanity check. Each graph result uses at most twelve distinct records. The baseline uses the twelve highest-scoring character TF-IDF matches, filtered by requested category. The missing-link experiment retains 396 randomly selected records (seed 118) and compares with the complete reference.

| Method | Macro precision | Macro recall | Exact set match |
| --- | ---: | ---: | ---: |
| Complete graph | 100% | 100% | 100% |
| TF-IDF top 12 | 21.78% | 30.09% | 19.21% |
| Graph missing 44 links | 86.84% | 77.68% | 68.42% |

An empty answer scores zero for precision and recall. All reference sets are nonempty. These 380 deterministic checks test consistency on a known schema. They cannot establish accuracy on unseen factory documents. The graph has explicit links while TF-IDF only ranks individual sentences. No embedding or LLM benchmark is implied.

## Optional integrations

**Neo4j** — Use a fresh, dedicated demo database. Set NEO4J_URI, NEO4J_USER and NEO4J_PASSWORD in your shell. Run `python graph.py --sync` once before starting the API. Cypher merges demo nodes and edges, then the API follows up to four hops. Sync is additive. Rebuild in a fresh database if links change. The static viewer remains independent of the database.

**Local question answering** — Run `ollama pull llama3.2` with Ollama running, then start FastAPI as above. Open the local viewer and select Ask local Ollama. The model translates the question into one allowed category. The server validates the sensor, queries the graph, and formats the answer from retrieved records. The public static viewer uses keyword matching. Model responses are simulated in the contract tests. SQL checks measure deterministic retrieval only.

**Local extraction audit** — With Ollama running locally and llama3.2 downloaded, run `python graph.py --ollama`. Set MODEL to change the model. The script compares JSON triples against the controlled parser and prints disagreements for human review. Model output never silently changes the graph.

## Scope

The source documents are short synthetic statements. This version does not ingest arbitrary PDFs, implement a certified digital twin or connect to live machinery. Keep the development API local. Before a pilot, test on reviewed historical changes with versioned documents and measure missing dependencies.
