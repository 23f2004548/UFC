"""Smoke test against local development servers using an isolated demo DB."""

import os
import secrets
from playwright.sync_api import sync_playwright

base = os.getenv("APP_URL", "http://127.0.0.1:5173")
with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path=os.getenv("CHROMIUM"))
    page = browser.new_page(viewport={"width": 1280, "height": 900})
    page.set_default_timeout(9000)
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))

    def visit(path, selector):
        page.goto(base + path)
        page.locator(selector).first.wait_for()
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), path
        print("OK", path, page.title(), flush=True)

    visit("/", ".entry")
    page.get_by_label("Search archive").fill("Khabib")
    page.locator(".entry").filter(has_text="Khabib Nurmagomedov").click()
    page.locator("article.entry").first.wait_for()
    assert page.locator("article.entry").count() == 13
    page.locator("article.entry").first.get_by_text("UFC 254", exact=False).click()
    page.locator("h1").filter(has_text="UFC 254").wait_for()
    page.locator("article.entry").first.get_by_text(
        "Justin Gaethje", exact=False
    ).click()
    page.locator("h1").filter(has_text="Justin Gaethje").wait_for()
    page.get_by_text("Demo season", exact=True).click()
    page.locator(".hero").wait_for()
    visit("/demo", ".hero")
    assert page.locator(".rowlink").count() == 5
    page.get_by_role("button", name="Flyweight").click()
    page.locator(".rowlink").first.get_by_text("Jo Hart").wait_for()
    page.get_by_role("button", name="Lightweight").click()
    if os.getenv("SCREEN"):
        page.evaluate("document.fonts.ready")
        page.screenshot(path=os.environ["SCREEN"])
    visit("/rankings", ".rowlink")
    page.get_by_label("Search fighters").fill("north")
    page.locator(".rowlink").nth(1).wait_for(state="detached")
    page.locator(".rowlink").click()
    page.get_by_text("12–2–1").wait_for()
    page.get_by_text("UFC only").click()
    page.get_by_text("8–2–1").wait_for()
    page.locator("summary").first.click()
    page.locator("table").first.wait_for()
    page.get_by_text("Save fighter").click()
    page.get_by_text("Create an account").click()
    page.get_by_label("Username").fill("demo_" + secrets.token_hex(5))
    page.locator("input[type=password]").fill(secrets.token_hex(14))
    page.locator("button[type=submit]").click()
    page.get_by_text("Saved fighters").wait_for()
    visit("/rankings", ".rowlink")
    page.get_by_label("Save Ari Vale").click()
    page.locator('button[aria-pressed=true][aria-label="Save Ari Vale"]').wait_for()
    visit("/account", ".rowlink")
    page.get_by_text("Ari Vale").wait_for()
    page.get_by_text("Sign out").click()
    page.locator("form").wait_for()
    visit("/replay", "ol li")
    first = page.locator("ol").inner_text()
    page.wait_for_function(
        "first=>document.querySelector('ol').innerText!==first", arg=first
    )
    page.wait_for_function("document.querySelectorAll('li').length>1")
    page.context.set_offline(True)
    page.get_by_text("Disconnected", exact=False).wait_for()
    page.context.set_offline(False)
    page.get_by_text("Connected", exact=True).wait_for(timeout=18000)
    page.get_by_text("Pause", exact=True).click()
    page.get_by_text("Resume at current moment").click()
    page.set_viewport_size({"width": 360, "height": 800})
    for path, selector in [
        ("/history/fighters", ".entry"),
        ("/history/events", ".entry"),
        ("/history/fighters/jon-jones", "article.entry"),
        ("/demo", ".hero"),
        ("/events", ".event"),
        ("/events/card-16", ".bout"),
        ("/rankings", ".rowlink"),
        ("/fighters/ari-vale", ".radar"),
        ("/analytics", ".bar"),
        ("/replay", "ol li"),
        ("/account", "form"),
    ]:
        visit(path, selector)
    assert not errors, errors
    browser.close()
