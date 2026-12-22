import io
import unittest

from fastapi.testclient import TestClient
from reportlab.pdfgen.canvas import Canvas

from app import app
from evidence import audit, overlap, pdf_review, snapshot
from graph import edges, records


class Review(unittest.TestCase):
    def test_review_examples(self):
        client = TestClient(app)
        for q, items in [
            (
                "Which procedures should I review for PT-09?",
                ["Calibration WI-07", "Etch SOP-15", "Etch SOP-16"],
            ),
            ("Which production lines depend on FT-12?", ["Line South", "Line West"]),
            ("Which tools use TS-42?", ["Coater F1"]),
            (
                "Which wafer batches are linked to TS-41?",
                ["Lot W-1014", "Lot W-1015", "Lot W-1016"],
            ),
            ("TS-42 devices", ["Gyroscope B20", "Gyroscope B22"]),
        ]:
            with self.subTest(q=q):
                self.assertEqual(
                    client.get("/api/ask", params={"q": q}).json()["review"], items
                )

    def test_refusal(self):
        c = TestClient(app)
        for q in [
            "Which tools do not use TS-41?",
            "TS-41 lots yesterday",
            "TS-41 or ZZ-999",
            "release TS-41 lots",
            "TS-41 lots excluding W-1014",
        ]:
            with self.subTest(q=q):
                self.assertEqual(c.get("/api/ask", params={"q": q}).status_code, 422)
                self.assertEqual(
                    c.post("/api/interpret", json={"question": q}).status_code, 422
                )

    def test_audit(self):
        self.assertIn(
            "Furnace M1 lacks serves", audit([e for e in edges if e["ref"] != "LAY-01"])
        )
        self.assertIn(
            "Conflicting reference BOM-21",
            audit(edges + [dict(edges[1], ref="BOM-21")]),
        )
        product = next(e for e in edges if e["r"] == "produces")
        self.assertIn(
            "Conflicting products for " + product["a"],
            audit(edges + [dict(product, ref="NEW", b="other")]),
        )

    def test_window(self):
        d = snapshot(edges)
        self.assertEqual((len(d["events"]), len(d["issues"])), (7, 6))

        def hits(a, b):
            return [
                e["id"]
                for e in overlap(
                    d["events"], "Sensor TS-41", "2026-10-12T" + a, "2026-10-12T" + b
                )
            ]

        self.assertEqual(hits("09:00Z", "10:00Z"), ["R02", "R03"])
        self.assertEqual(hits("10:00+01:00", "10:10+01:00"), ["R03"])
        with self.assertRaises(ValueError):
            hits("10:00Z", "09:00Z")
        with self.assertRaises(ValueError):
            hits("08:00", "09:00")

    def test_pdf(self):
        f = io.BytesIO()
        pdf = Canvas(f)
        for line in [
            records[0],
            records[1].replace("BOM-22", "BOM-21"),
            records[0].replace("BOM-21", "NEW"),
            "unstructured",
        ]:
            pdf.drawString(10, 700, line)
            pdf.showPage()
        pdf.save()
        self.assertEqual(
            [(r["page"], r["status"]) for r in pdf_review(f, edges)],
            list(enumerate(["match", "conflict", "new", "unparsed"], 1)),
        )
