"""Chromium smoke tests against a local, unpublished copy of the site."""
import json
import threading
import unittest
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from playwright.sync_api import expect, sync_playwright

ROOT = Path(__file__).resolve().parents[1]
DATA = json.loads((ROOT / "data/portfolio.json").read_text(encoding="utf-8"))


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


class BrowserSmoke(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), partial(QuietHandler, directory=ROOT))
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()
        cls.base = f"http://127.0.0.1:{cls.server.server_port}/"
        cls.addClassCleanup(cls.server.server_close)
        cls.addClassCleanup(cls.server.shutdown)
        cls.playwright = sync_playwright().start()
        cls.addClassCleanup(cls.playwright.stop)
        cls.browser = cls.playwright.chromium.launch()
        cls.addClassCleanup(cls.browser.close)

    def setUp(self):
        self.context = self.browser.new_context(viewport={"width": 1280, "height": 800})
        self.addCleanup(self.context.close)
        self.page = self.context.new_page()
        self.errors = []
        self.page.on("pageerror", lambda error: self.errors.append(str(error)))
        self.page.on("response", lambda response: self.errors.append(
            f"{response.status} {response.url}") if response.url.startswith(self.base)
            and response.status >= 400 else None)

    def tearDown(self):
        self.assertEqual(self.errors, [])

    def assert_route(self, route):
        self.page.goto(self.base + "#" + route)
        expect(self.page.locator(f'#links [data-route="{route}"]')).to_have_attribute("aria-current", "page")
        expect(self.page.locator("#app h1")).to_be_visible()

    def test_primary_routes_and_project_details(self):
        for route in ("home", "career", "skills", "achievements", "publications", "projects", "contact"):
            with self.subTest(route=route):
                self.assert_route(route)
        for project in DATA["projects"]:
            with self.subTest(project=project["id"]):
                self.page.goto(self.base + "#project-" + project["id"])
                expect(self.page.locator("#app h1")).to_have_text(project["title"])

    def test_cv_download_and_figure_lightbox(self):
        self.assert_route("home")
        response = self.page.request.get(self.base + DATA["profile"]["cv"])
        self.assertEqual(response.status, 200)
        self.assertTrue(response.body().startswith(b"%PDF-"))
        project = next(p for p in DATA["projects"] if p.get("gallery"))
        self.page.goto(self.base + "#project-" + project["id"])
        self.page.locator("[data-zoom]").first.click()
        expect(self.page.locator("dialog.lightbox")).to_be_visible()
        expect(self.page.locator("dialog.lightbox img")).to_have_attribute("src", project["gallery"][0]["src"])
        self.page.get_by_role("button", name="Close", exact=True).click()
        expect(self.page.locator("dialog.lightbox")).not_to_be_visible()

    def test_theme_persists_and_mobile_menu_opens(self):
        self.assert_route("home")
        self.page.locator("#theme").click()
        expect(self.page.locator("html")).to_have_attribute("data-mode", "dark")
        self.page.reload()
        expect(self.page.locator("html")).to_have_attribute("data-mode", "dark")
        self.page.set_viewport_size({"width": 390, "height": 844})
        menu = self.page.locator("#menu")
        menu.click()
        expect(menu).to_have_attribute("aria-expanded", "true")
        self.page.locator('#links [data-route="projects"]').click()
        expect(menu).to_have_attribute("aria-expanded", "false")
        expect(self.page.locator('#links [data-route="projects"]')).to_have_attribute("aria-current", "page")

    def test_malformed_hash_recovers_to_home(self):
        self.assert_route("projects")
        self.page.goto(self.base + "#%E0%A4%A")
        expect(self.page.locator('#links [data-route="home"]')).to_have_attribute("aria-current", "page")
        expect(self.page.locator("#app h1")).to_be_visible()


if __name__ == "__main__":
    unittest.main()
