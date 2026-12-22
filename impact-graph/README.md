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

Open **Check a maintenance window**. On 12 October 2026 from 09:00 to 10:00 UTC, two of the three scheduled lots have matching tool runs. R02 places W-1015 on M1 and R03 places W-1016 on M2. W-1014's M1 run ends at exactly 09:00, so it falls outside the window. Change the start to 08:45 and all three appear.

The [simulated log](data/events.csv) includes 13 rows. Seven pass validation. Expand **Log validation** to inspect the six flagged rows, including conflicting IDs, a repeated run and an impossible time interval. Missing coverage leaves exposure unknown. A matching run cannot establish a defect or justify a release. The evidence export covers the selected graph paths. The window only filters the log panel.

## What happens when a record is missing?

Remove just `LAY-01`, the link between Furnace M1 and Line North, and repeat the TS-41 query. **The review list drops from three lots to one.** W-1014 and W-1015 disappear even though their schedule entries still exist.

That failure matters because an incomplete list can look convincing. The [input audit](evidence.py) now blocks a rebuild if a linked tool has no line, a linked line has no scheduled lots, or a scheduled lot lacks its product. It also checks duplicate references and conflicting product assignments. The experiment below deliberately removes links after validation. Redundant paths can hide missing facts, so passing validation cannot establish completeness.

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

The public demo and API share a restricted question grammar. Try `TS-41 lots` or `Which tools use TS-41?`. A second ID, negation, time qualifier or unsupported request triggers a refusal. The viewer hides stale answers and disables export until a valid selection. Use the lot selector for reverse lookup. The demo does not interpret arbitrary engineering documents or operate equipment.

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

## Reproduce the engineering checks

| Check | Command | Verified scope |
| --- | --- | --- |
| Log reconciliation | `python evidence.py` | Synthetic tool, schedule and time consistency |
| PDF review | `python evidence.py review.pdf` | Trusted text PDFs with one controlled record per line, such as `BOM-21\|Sensor TS-41 feeds Furnace M1.` |
| Traversal | `python benchmark.py` | Same evidence paths with a full scan and an adjacency index |
| Browser | `python browser_check.py` | Chromium at 390 and 1280 pixels after `pip install playwright` and `python -m playwright install chromium` |
| Container | `docker build -t impact-graph .` then `docker run --rm -p 127.0.0.1:8000:8000 impact-graph` | Standalone viewer and API. Run optional integrations on the host separately. |

The PDF command returns page numbers and flags each line as a match, conflict, new claim or unparsed text. Compare new claims with source records before editing the dataset. Scans require separate OCR. No PDF changes the graph automatically.

On one Python 3.12 cloud run with 100,000 edges, index construction took 115 ms. Median TS-41 traversal took 33.35 ms by scanning and 0.0055 ms with the index. The test adds disconnected edges and holds the reachable graph fixed. It measures lookup cost only. Dense paths, concurrent users and database latency need separate tests.

## Optional integrations

**Neo4j** — Use a dedicated demo database. Set NEO4J_URI, NEO4J_USER and NEO4J_PASSWORD. Both `python graph.py --sync` and `python integration.py --neo4j` replace the synthetic-v2 ImpactFabV2 nodes and delete their attached relationships in one transaction. Keep unrelated records separate. The integration check compared every path by source ID for 76 sensors against Neo4j Community 5.26.0. All matched. Cypher supports four hops in the current schema.

**Ollama** — Start Ollama locally, run `ollama pull qwen2.5:0.5b` and `python integration.py --ollama`. In the local viewer, enter a supported question and choose **Ask local Ollama**. The model independently classifies the request. The API requires agreement with the grammar before retrieving evidence. The final prompt passed five TS-41 category smoke tests with Ollama 0.6.8. Earlier prompts misclassified questions. These five examples do not measure general language understanding. The public site runs without a model.

For an experimental comparison of model-generated triples with the parser, run `python graph.py --ollama`. Set MODEL to change models. Review disagreements manually.

## What remains unvalidated

The next useful test is a blinded review of completed, anonymized change tickets with a quality engineer. Freeze expected lots and supporting documents before running queries. Record missed lots, unnecessary reviews, abstentions and time per ticket against the current workflow. No factory accuracy or time savings are claimed.
