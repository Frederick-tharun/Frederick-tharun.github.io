"""Run after installing Playwright and its Chromium browser."""

import os
from pathlib import Path

from playwright.sync_api import sync_playwright

with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path=os.getenv("CHROMIUM"))
    for width in [390, 1280]:
        p = browser.new_page(viewport=dict(width=width, height=840))
        errors = []
        p.on("pageerror", lambda e: errors.append(str(e)))
        p.goto(Path("docs/index.html").resolve().as_uri())
        assert not errors, errors
        p.select_option("#sensor", label="Sensor TS-41")
        p.click("#history summary")
        result = p.inner_text("#result")
        assert "R02" in result and "R03" in result and "R01" not in result, result
        for i in range(4):
            p.select_option("#scenario", index=i)
            for button in p.locator("#ideas button").all():
                button.click()
                assert p.is_enabled("#save"), p.input_value("#q")
        for q in [
            "TS-41 lots yesterday",
            "TS-41 ZZ-99",
            "Which tools do not use TS-41?",
            "TS-41 lots",
        ]:
            p.fill("#q", q)
            p.press("#q", "Enter")
            assert p.is_enabled("#save") == (q == "TS-41 lots"), q
        p.select_option("#lot", label="Lot W-1016")
        assert p.locator("#back button").count() == 3
        p.locator("#back button").first.click()
        assert not errors, errors
        print(width, "passed")
    browser.close()
