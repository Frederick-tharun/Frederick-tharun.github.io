"""Offline integrity checks for the content-driven portfolio."""
import json
import re
import unittest
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
DATA = json.loads((ROOT / "data/portfolio.json").read_text(encoding="utf-8"))


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.urls = []

    def handle_starttag(self, tag, attrs):
        for key, value in attrs:
            if value and ((tag in ("link", "a") and key == "href")
                          or (tag in ("script", "img") and key == "src")):
                self.urls.append(value)


class PortfolioIntegrity(unittest.TestCase):
    def assert_asset(self, value, base=ROOT):
        parts = urlsplit(value)
        if parts.scheme or parts.netloc or not parts.path:
            return
        path = (ROOT / unquote(parts.path[1:]) if parts.path.startswith("/")
                else base / unquote(parts.path)).resolve()
        self.assertTrue(path.is_relative_to(ROOT), f"Asset escapes repository: {value}")
        self.assertTrue(path.exists(), f"Missing asset: {value}")
        if path.is_dir():
            self.assertTrue((path / "index.html").is_file(), f"No index: {value}")

    def test_project_ids_and_required_content(self):
        projects = DATA["projects"]
        self.assertTrue(projects)
        seen = set()
        for project in projects:
            with self.subTest(project=project["id"]):
                key = project["id"]
                self.assertRegex(key, r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
                self.assertNotIn(key, seen)
                seen.add(key)
                for field in ("title", "summary", "status", "period", "problem"):
                    self.assertIsInstance(project[field], str)
                    self.assertTrue(project[field].strip(), field)
                for field in ("categories", "tags", "approach", "results"):
                    self.assertIsInstance(project[field], list)
                    self.assertTrue(project[field], field)

    def test_all_project_images_and_cv_exist(self):
        profile = DATA["profile"]
        self.assert_asset(profile["cv"])
        cv = ROOT / profile["cv"]
        with cv.open("rb") as file:
            self.assertEqual(file.read(5), b"%PDF-")
        if profile.get("photo"):
            self.assert_asset(profile["photo"])
        for project in DATA["projects"]:
            with self.subTest(project=project["id"]):
                if project.get("image"):
                    self.assert_asset(project["image"])
                for figure in project.get("gallery", []):
                    self.assert_asset(figure["src"])
                    self.assertTrue(figure["caption"].strip())

    def test_html_local_links_and_assets(self):
        for page in (ROOT / "index.html", ROOT / "impact-graph/index.html"):
            parser = Links()
            parser.feed(page.read_text(encoding="utf-8"))
            for link in parser.urls:
                with self.subTest(page=page.name, link=link):
                    self.assert_asset(link, page.parent)


if __name__ == "__main__":
    unittest.main()
