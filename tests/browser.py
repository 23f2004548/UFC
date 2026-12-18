"""Exercise the app against a temporary database with both development servers running."""

from playwright.sync_api import sync_playwright
import os
import secrets

with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path=os.getenv("CHROMIUM"))
    p = b.new_page(viewport={"width": 1280, "height": 920})
    p.set_default_timeout(15000)
    errors = []
    p.on("pageerror", lambda err: errors.append(str(err)))

    def visit(path, selector):
        p.goto(os.getenv("APP_URL", "http://127.0.0.1:5173") + path)
        p.locator(selector).first.wait_for()
        assert p.evaluate("document.documentElement.scrollWidth<=innerWidth"), path
        assert "demo" not in p.locator("body").inner_text().lower()
        print("OK", path, flush=True)

    visit("/", ".bill")
    if os.getenv("SCREEN"):
        p.evaluate("document.fonts.ready")
        p.screenshot(path=os.environ["SCREEN"])
    p.get_by_text("Fight center", exact=True).click()
    p.locator(".scoreboard").wait_for()
    visit("/history/fighters", ".entry")
    p.get_by_label("Search archive").fill("khabib")
    p.locator(".entry").filter(has_text="Khabib Nurmagomedov").click()
    p.locator("article.entry").first.wait_for()
    assert p.locator("article.entry").count() == 13
    p.get_by_text("Save fighter", exact=True).click()
    p.get_by_text("Create an account").click()
    p.get_by_label("Username").fill("reader_" + secrets.token_hex(4))
    p.locator("input[type=password]").fill(secrets.token_hex(16))
    p.locator("button[type=submit]").click()
    p.get_by_text("Saved fighters").wait_for()
    visit("/history/fighters/khabib-nurmagomedov", "article")
    p.get_by_text("Save fighter", exact=True).click()
    p.get_by_role("button", name="Saved", exact=True).wait_for()
    visit("/account", ".cardline")
    p.get_by_text("Khabib Nurmagomedov", exact=True).click()
    p.locator("article.entry").first.get_by_text("Stats", exact=True).click()
    p.get_by_text("Round 1", exact=True).click()
    p.get_by_text("23 / 60", exact=True).first.wait_for()
    p.get_by_text("Compare UFC records", exact=False).click()
    p.get_by_text("Previous meetings").wait_for()
    visit("/rankings", ".cardline")
    p.get_by_role("button", name="Women").click()
    p.locator(".cardline").first.get_by_text("Kayla Harrison", exact=False).wait_for()
    p.get_by_text("Record book", exact=True).click()
    p.locator("select").first.select_option(label="Lightweight")
    p.locator(".cardline").first.wait_for()
    p.set_viewport_size({"width": 360, "height": 800})
    for path, sel in [
        ("/", ".bill"),
        ("/history/events", ".entry"),
        ("/history/fighters/jon-jones", "article"),
        ("/fight/59eea37af7efb06c", ".duel"),
        ("/rankings", ".cardline"),
        ("/compare", ".duel"),
        ("/news", ".story"),
        ("/schedule", ".fixture"),
        ("/account", ".cardline"),
    ]:
        visit(path, sel)
    assert not errors, errors
    b.close()
