"""Small fixed product-impact benchmark. Equal budget of eight source records."""

from graph import edges, ask
from sklearn.feature_extraction.text import TfidfVectorizer

gold = {
    "TS-41": {"Seal A10", "Seal A11", "Valve B20"},
    "FT-12": {"Valve B20", "Valve B22"},
    "PT-09": {"Cover C31", "Seal A10", "Seal A11"},
    "TS-42": {"Valve B20", "Valve B22"},
}
if __name__ == "__main__":
    v = TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5))
    matrix = v.fit_transform([e["text"] for e in edges])
    for key, expected in gold.items():
        q = f"Which products depend on {key}?"
        sim = (matrix @ v.transform([q]).T).toarray().ravel()
        top = sorted(range(len(edges)), key=lambda i: (-sim[i], edges[i]["ref"]))[:8]
        chains = ask(q)
        refs = {e["ref"] for p in chains for e in p}
        assert len(refs) <= 8
        target = {e["ref"] for e in edges if e["b"] in expected}
        print(
            key,
            "product evidence recall / graph",
            len(refs & target) / len(target),
            "TF-IDF",
            len(target & {edges[i]["ref"] for i in top}) / len(target),
        )
        retrieved = {edges[i]["ref"] for i in top}
        print(
            "Product precision graph / TF-IDF",
            len(target & refs)
            / len([e for e in edges if e["ref"] in refs and e["r"] == "produces"]),
            len(target & retrieved)
            / len([e for e in edges if e["ref"] in retrieved and e["r"] == "produces"]),
        )
