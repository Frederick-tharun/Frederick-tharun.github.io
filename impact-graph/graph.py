"""Directed change propagation with line-level evidence."""

import json
import os
import re
from pathlib import Path
from urllib.request import Request, urlopen

from evidence import audit

ROOT = Path(__file__).parent
records = (ROOT / "data/records.txt").read_text().splitlines()


def extract(line):
    ref, text = line.split("|", 1)
    match = re.fullmatch(
        r"([\w -]+?) (feeds|serves|schedules|produces|requires) ([\w -]+)\.", text
    )
    if not match or not re.fullmatch(r"[A-Z0-9-]+", ref):
        raise ValueError(line)
    a, r, b = match.groups()
    return dict(ref=ref, text=text, a=a, r=r, b=b)


edges = list(map(extract, records))

problems = audit(edges)
if problems:
    raise ValueError(problems)
sensors = sorted({e["a"] for e in edges if e["r"] == "feeds"})


def index_links(links):
    index = {}
    for e in links:
        index.setdefault(e["a"], []).append(e)
    return index


INDEX = index_links(edges)


def traverse(sensor, index):
    result = []

    def visit(node, seen, chain):
        for edge in index.get(node, ()):
            dest = edge["b"]
            if dest in seen:
                continue
            path = chain + [edge]
            result.append(path)
            visit(dest, seen | {dest}, path)

    visit(sensor, {sensor}, [])
    return result


def paths(sensor, links=edges):
    if sensor not in sensors:
        raise ValueError("Unknown sensor")
    return traverse(sensor, INDEX if links is edges else index_links(links))


def database(write=False, sensor=None):
    from neo4j import GraphDatabase

    with GraphDatabase.driver(
        os.environ["NEO4J_URI"],
        auth=(os.getenv("NEO4J_USER", "neo4j"), os.environ["NEO4J_PASSWORD"]),
    ) as driver:
        with driver.session() as session:
            if write:

                def refresh(tx):
                    tx.run(
                        "MATCH (n:ImpactFabV2) WHERE n.dataset='synthetic-v2' DETACH DELETE n"
                    ).consume()
                    tx.run(
                        """UNWIND $edges AS e
                MERGE (a:ImpactFabV2 {dataset:'synthetic-v2',name:e.a})
                MERGE (b:ImpactFabV2 {dataset:'synthetic-v2',name:e.b})
                MERGE (a)-[r:IMPACT_LINK {ref:e.ref}]->(b)
                SET r.kind=e.r, r.source=e.text""",
                        edges=edges,
                    ).consume()

                session.execute_write(refresh)
                return
            rows = session.run(
                """MATCH p=(:ImpactFabV2 {dataset:'synthetic-v2',name:$sensor})-[:IMPACT_LINK*1..4]->(:ImpactFabV2)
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


# Full-question grammar shared by Python and the generated offline viewer.
TERMS = {
    "feeds": "machines?|tools?|equipment",
    "serves": "(?:production )?lines?",
    "schedules": "(?:wafer )?(?:lots?|batch(?:es)?)|runs?",
    "produces": "products?|devices?",
    "requires": "documents?|procedures?|manuals?|sops?",
}
RULES = {
    k: rf"(?:(?:which|what|show|list) (?:{w}) (?:depend on|use|are linked to|should i review for|should i check for|for) (?:sensor )?@|(?:sensor )?@ (?:{w}))"
    for k, w in TERMS.items()
}
RULES["all"] = (
    r"(?:what could be affected if we replace @|what happens if @ is replaced|what depends on @|(?:all impacts? (?:for )?)?@)"
)


def parse(q):
    text = " ".join(q.lower().split()).removesuffix("?").strip()
    ids = re.findall(r"[a-z]{2}-[0-9]+", text)
    if len(ids) != 1 or "Sensor " + ids[0].upper() not in sensors:
        raise ValueError("Enter exactly one known sensor ID.")
    for kind, rule in RULES.items():
        if re.fullmatch(rule, text.replace(ids[0], "@")):
            return "Sensor " + ids[0].upper(), kind
    raise ValueError(
        "Unsupported question. Choose a suggested question or use the time window for history."
    )


def ask(q):
    return report(*parse(q), bool(os.getenv("NEO4J_URI")))


def check_llm():
    """Optional independent local extraction audit. Never insert unverified triples."""
    for e in edges:
        body = dict(
            model=os.getenv("MODEL", "qwen2.5:0.5b"),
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
        from evidence import snapshot

        html = (
            (ROOT / "template.html")
            .read_text()
            .replace("/*RULES*/ null", json.dumps(RULES))
            .replace(
                "/*AUDIT*/ null", json.dumps(snapshot(edges)).replace("<", r"\u003c")
            )
            .replace("/*DATA*/ null", json.dumps(edges, separators=(",", ":")))
        )
        (ROOT / "docs/index.html").write_text(html)
