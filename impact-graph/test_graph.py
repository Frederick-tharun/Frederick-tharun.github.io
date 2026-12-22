import unittest
from fastapi.testclient import TestClient
from app import app
from evaluate import gold
from graph import ask, edges, extract, paths, sensors


class TestGraph(unittest.TestCase):
    def test_products(self):
        for k, g in gold.items():
            self.assertEqual({p[-1]["b"] for p in ask(k + " products")}, g)

    def test_shared(self):
        self.assertEqual(
            len([p for p in ask("FT-12 products") if p[-1]["b"] == "Valve B20"]), 2
        )

    def test_refs(self):
        self.assertEqual(len(edges), len({e["ref"] for e in edges}))

    def test_ambiguity(self):
        for q in ["TS-410", "TS-41 TS-42", "TS-41 lines products", "unknown"]:
            with self.assertRaises(ValueError):
                ask(q)

    def test_cycle(self):
        a = edges[0]
        self.assertEqual(len(paths(a["a"], [a, dict(a, a=a["b"], b=a["a"])])), 1)

    def test_invalid(self):
        with self.assertRaises(ValueError):
            extract("test|unstructured")

    def test_api(self):
        c = TestClient(app)
        self.assertEqual(c.get("/api/sensors").json(), sensors)
        self.assertEqual(c.get("/api/ask?q=bad").status_code, 422)
        self.assertEqual(
            c.get("/api/ask?q=PT-09+machines").json()["review"],
            ["Press P1", "Press P2"],
        )
        self.assertIn("Impact Graph", c.get("/").text)

    def test_sql(self):
        from evaluate import oracle

        cases = oracle()
        self.assertEqual(len(cases), 304)
        for (sensor, category), expected in cases.items():
            with self.subTest(sensor=sensor, category=category):
                self.assertEqual(
                    {p[-1]["b"] for p in ask(sensor + " " + category)}, expected
                )

    def test_disconnect(self):
        reduced = [e for e in edges if e["ref"] != "LAY-01"]
        self.assertFalse(
            any(p[-1]["b"] == "Seal A10" for p in paths("Sensor TS-41", reduced))
        )

    def test_shared_survives(self):
        reduced = [e for e in edges if e["ref"] != "LAY-02"]
        self.assertTrue(
            any(p[-1]["b"] == "Valve B20" for p in paths("Sensor FT-12", reduced))
        )
