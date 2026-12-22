# Impact Graph | Semiconductor change impact analysis

**A technician needs to replace temperature sensor TS-41 before the next shift. Which wafer lots should the quality engineer review?**

[Try the live demo](https://frederick-tharun.github.io/impact-graph/) · [Inspect the source records](data/records.txt) · [See the evaluation](#what-happens-when-a-record-is-missing)

In this simulated automotive sensor factory, the equipment register connects TS-41 to two furnaces. The production schedule lists wafer lots by line. Searching the schedule for `TS-41` returns nothing because the sensor ID never appears there.

Impact Graph connects those records. It gives the engineer a list of scheduled lots to check, the procedures to consult and the evidence behind each result.

> This independent portfolio project uses synthetic data. It has no Bosch affiliation and contains no employer or customer records.

## A change review in 60 seconds

Open the demo, keep **Sensor replacement** and **TS-41** selected, then click **Wafer lots**. Three batches appear across two lines.

```mermaid
flowchart TD
    S["Temperature sensor TS-41"] --> A["Furnace M1"]
    S --> B["Furnace M2"]
    A --> N["Line North"]
    B --> T["Line South"]
    N --> X["W-1014 · Accelerometer A10"]
    N --> Y["W-1015 · Accelerometer A11"]
    T --> Z["W-1016 · Gyroscope B20"]
```

| Engineering question | What the graph shows | What to check next |
| --- | --- | --- |
| Why is W-1016 on the list? | `BOM-22` connects TS-41 to M2, `LAY-02` connects M2 to Line South and `ORD-12` schedules W-1016 there. | Compare the lot’s actual processing time with the maintenance window. |
| Which instructions apply? | **Documents** shows Calibration WI-04 and Thermal SOP-11. Both furnaces reference the same thermal procedure. | Confirm which revisions were in force. |
| What if the investigation starts with a lot? | Select **W-1016** under **Find upstream sensors by lot** to see FT-12, TS-41 and TS-42. | Select each sensor to inspect the route through the equipment. |

**Try a case with two paths.** Choose **FT-12 → Products → Gyroscope B20**. Both Furnace M2 and Coater F1 serve Line South. The viewer counts B20 once and keeps both paths for the reviewer. **Export evidence** downloads the full selected category as JSON.

The schedule identifies **candidates for review**. Establishing actual exposure requires timestamped tool logs and an approved change window. A connection alone cannot establish a defect or justify a lot release.

## What happens when a record is missing?

Remove just `LAY-01`, the link between Furnace M1 and Line North, and repeat the TS-41 query. **The review list drops from three lots to one.** W-1014 and W-1015 disappear even though their schedule entries still exist.

That failure matters because an incomplete list can look convincing. Before using this approach in a factory, I would flag equipment with missing line assignments and validate the results against completed change reviews.

### Reproducible evaluation

The dataset contains **440 statements, 76 sensors and 71 wafer lots**. The evaluation checks five questions per sensor across tools, lines, lots, products and documents. Separately written SQL joins provide expected answers for all 380 checks.

| Retrieval method | Mean precision | Mean recall | Exact answer sets |
| --- | ---: | ---: | ---: |
| Complete graph | 100% | 100% | 100% |
| Graph with 44 links removed | 86.84% | 77.68% | 68.42% |
| TF-IDF text search, top 12 | 21.78% | 30.09% | 19.21% |

The complete graph agrees with SQL on the same synthetic facts. The missing-link experiment shows how much that agreement depends on the input data. These tests do not measure performance on real production records or time saved by engineers.

<details>
<summary>Scoring and experiment design</summary>

- [evaluate.py](evaluate.py) compares distinct returned items with the expected set. Precision measures how many returned items belong there. Recall measures how many expected items were found. Exact match requires the entire set to agree.
- Scores are averaged across questions. Every reference set contains at least one item. Empty answers score zero.
- The incomplete graph retains 396 randomly selected records using seed 118. The SQL reference stays complete.
- The graph follows explicit links and uses at most 12 distinct records per question. The text baseline ranks individual statements by character TF-IDF similarity and filters the top 12 by category. This comparison covers lexical search only.
- [test_graph.py](test_graph.py) includes four hand-labelled product cases, shared paths, malformed input, cycle handling and API checks.

</details>

## How the application works

[generate.py](generate.py) extends the [base scenario](data/base.txt) with 24 simulated production cells. [graph.py](graph.py) parses each controlled sentence into a directed relationship with a source ID. The traversal follows each path while preventing cycles.

| Component | Role |
| --- | --- |
| [Browser viewer](docs/index.html) | Runs locally in the browser with embedded data. Four scenarios offer suggested questions. The free-text field accepts one sensor ID and an optional category. |
| [FastAPI](app.py) | Exposes sensor lookup and evidence paths for local applications. |
| Neo4j, optional | Runs dependency queries in Cypher over up to four hops. |
| Ollama, optional | Maps a question to a supported category. The graph supplies the answer and source records. |

The public demo uses browser traversal and keyword matching. Unknown categories display the full downstream view. Use the lot selector for reverse lookup. The demo does not interpret arbitrary engineering documents or operate equipment.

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

To regenerate the synthetic data, run `python generate.py` followed by `python graph.py`. Rebuild the viewer after changing [template.html](template.html) or the data. Keep the development API local.

## Optional integrations

**Neo4j** — Use a fresh, dedicated demo database. Set NEO4J_URI, NEO4J_USER and NEO4J_PASSWORD in your shell. Run `python graph.py --sync` once before starting the API. Cypher merges demo nodes and edges, then the API follows up to four hops. Sync is additive. Rebuild in a fresh database if links change. The static viewer remains independent of the database.

**Local question answering** — Run `ollama pull llama3.2` with Ollama running, then start FastAPI as above. Open the local viewer and select Ask local Ollama. The model translates the question into one allowed category. The server validates the sensor, queries the graph, and formats the answer from retrieved records. The public static viewer uses keyword matching. Model responses are simulated in the contract tests. SQL checks measure deterministic retrieval only.

**Local extraction audit** — With Ollama running locally and llama3.2 downloaded, run `python graph.py --ollama`. Set MODEL to change the model. The script compares JSON triples against the controlled parser and prints disagreements for human review. Model output never silently changes the graph.
