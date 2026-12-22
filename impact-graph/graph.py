"""Directed change propagation with line-level evidence."""

from pathlib import Path
import os, re, json
from urllib.request import Request, urlopen

ROOT = Path(__file__).parent
records = (ROOT / "data/records.txt").read_text().splitlines()


def extract(line):
    ref, text = line.split("|", 1)
    match = re.fullmatch(
        r"([\w -]+?) (feeds|serves|schedules|produces|requires) ([\w -]+)\.", text
    )
    if not match:
        raise ValueError(line)
    a, r, b = match.groups()
    return dict(ref=ref, text=text, a=a, r=r, b=b)


edges = list(map(extract, records))
sensors = sorted({e["a"] for e in edges if e["r"] == "feeds"})


def paths(sensor, links=edges):
    if sensor not in sensors:
        raise ValueError("Unknown sensor")
    result = []

    def visit(node, seen, chain):
        for edge in links:
            dest = edge["b"]
            if edge["a"] != node or dest in seen:
                continue
            path = chain + [edge]
            result.append(path)
            visit(dest, seen | {dest}, path)

    visit(sensor, {sensor}, [])
    return result


def database(write=False, sensor=None):
    from neo4j import GraphDatabase

    with GraphDatabase.driver(
        os.environ["NEO4J_URI"],
        auth=(os.getenv("NEO4J_USER", "neo4j"), os.environ["NEO4J_PASSWORD"]),
    ) as driver:
        with driver.session() as session:
            if write:
                session.run(
                    """UNWIND $edges AS e
                MERGE (a:ImpactDemo {name:e.a})
                MERGE (b:ImpactDemo {name:e.b})
                MERGE (a)-[r:IMPACT_LINK {ref:e.ref}]->(b)
                SET r.kind=e.r, r.source=e.text""",
                    edges=edges,
                ).consume()
                return
            rows = session.run(
                """MATCH p=(:ImpactDemo {name:$sensor})-[:IMPACT_LINK*1..4]->(:ImpactDemo)
                RETURN [r IN relationships(p) | r.ref] AS refs""",
                sensor=sensor,
            )
            lookup = {e["ref"]: e for e in edges}
            return [[lookup[k] for k in row["refs"]] for row in rows]


def report(sensor, kind="all", use_db=False):
    if sensor not in sensors:
        raise ValueError("Unknown sensor")
    chains = database(sensor=sensor) if use_db else paths(sensor)
    return [p for p in chains if kind == "all" or p[-1]["r"] == kind]


def ask(q):
    matches = [
        s for s in sensors if s.split()[-1].lower() in re.findall(r"[\w-]+", q.lower())
    ]
    if len(matches) != 1:
        raise ValueError("Include exactly one sensor ID, e.g. TS-41")
    kinds = [
        k
        for k, w in [
            ("schedules", "lots?|batch(?:es)?"),
            ("produces", "products?|devices?"),
            ("serves", "lines?"),
            ("feeds", "machines?|tools?|equipment"),
            ("requires", "documents?|procedures?|manuals?|sops?"),
        ]
        if re.search(r"\b(" + w + r")\b", q.lower())
    ]
    if len(kinds) > 1:
        raise ValueError("Ask for one category or all impacts")
    return report(
        matches[0], kinds[0] if kinds else "all", bool(os.getenv("NEO4J_URI"))
    )


def check_llm():
    """Optional independent local extraction audit. Never insert unverified triples."""
    for e in edges:
        body = dict(
            model=os.getenv("MODEL", "llama3.2"),
            stream=False,
            format="json",
            prompt="Extract exact subject, verb and object as JSON keys a,r,b without punctuation. "
            + e["text"],
        )
        with urlopen(
            Request(
                "http://localhost:11434/api/generate",
                data=json.dumps(body).encode(),
                headers={"Content-Type": "application/json"},
            ),
            timeout=120,
        ) as response:
            pred = json.loads(json.load(response)["response"])
        print(
            e["ref"],
            "match" if all(pred.get(k) == e[k] for k in "arb") else "review",
            pred,
        )


if __name__ == "__main__":
    import sys

    if "--sync" in sys.argv:
        database(True)
    elif "--ollama" in sys.argv:
        check_llm()
    else:
        html = (
            (ROOT / "template.html")
            .read_text()
            .replace("/*DATA*/ null", json.dumps(edges, separators=(",", ":")))
        )
        (ROOT / "docs/index.html").write_text(html)
