"""Evaluate category retrieval and sensitivity to missing edges."""

from graph import edges, ask
from sklearn.feature_extraction.text import TfidfVectorizer

gold = {
    "TS-41": {"Accelerometer A10", "Accelerometer A11", "Gyroscope B20"},
    "FT-12": {"Gyroscope B20", "Gyroscope B22"},
    "PT-09": {"Pressure-die C31", "Accelerometer A10", "Accelerometer A11"},
    "TS-42": {"Gyroscope B20", "Gyroscope B22"},
}
import sqlite3, random
from graph import sensors, paths, ROOT
from statistics import mean


def oracle():
    """Relational cross-check using independent parsing and fixed joins."""
    db = sqlite3.connect(":memory:")
    db.execute("create table links(a,r,b)")
    for row in (ROOT / "data/records.txt").read_text().splitlines():
        words = row.split("|")[1].rstrip(".").split()
        db.execute(
            "insert into links values(?,?,?)",
            (" ".join(words[:2]), words[2], " ".join(words[3:])),
        )
    result = {}
    for s in sensors:
        for category, relations in dict(
            machines=["feeds"],
            lines=["feeds serves"],
            lots=["feeds serves schedules"],
            products=["feeds serves schedules produces"],
            documents=["requires", "feeds requires"],
        ).items():
            labels = set()
            for chain in relations:
                query = "select ?"
                for _ in chain.split():
                    query = "select b from links where a in (" + query + ") and r=?"
                labels.update(x[0] for x in db.execute(query, [s, *chain.split()]))
            assert labels
            result[s, category] = labels
    return result


def score(actual, expected):
    hit = len(actual & expected)
    return hit / max(1, len(actual)), hit / len(expected), int(actual == expected)


if __name__ == "__main__":
    v = TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5))
    matrix = v.fit_transform([e["text"] for e in edges])
    rng = random.Random(118)
    sparse = rng.sample(edges, round(len(edges) * 0.9))
    metrics = {k: [] for k in ["Graph", "TF-IDF", "Incomplete graph"]}
    for (sensor, category), expected in oracle().items():
        q = f"Which {category} depend on {sensor.split()[1]}?"
        rel = {
            "machines": "feeds",
            "lines": "serves",
            "lots": "schedules",
            "products": "produces",
            "documents": "requires",
        }[category]
        sim = (matrix @ v.transform([q]).T).toarray().ravel()
        top = sorted(range(len(edges)), key=lambda i: (-sim[i], edges[i]["ref"]))[:12]
        chains = ask(q)
        assert len({e["ref"] for p in chains for e in p}) <= 12
        predictions = [
            {p[-1]["b"] for p in chains},
            {edges[i]["b"] for i in top if edges[i]["r"] == rel},
            {p[-1]["b"] for p in paths(sensor, sparse) if p[-1]["r"] == rel},
        ]
        for key, pred in zip(metrics, predictions):
            metrics[key].append(score(pred, expected))
    for key, rows in metrics.items():
        print(key, len(rows), *[round(mean(col), 4) for col in zip(*rows)])
