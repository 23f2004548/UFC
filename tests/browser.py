"""Exercise the app against a temporary database with both development servers running."""

from playwright.sync_api import sync_playwright
import json
from pathlib import Path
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

    # Exercise offline photo fallback without using Commons during testing.
    p.route("https://*.wikimedia.org/**", lambda r: r.abort())
    visit("/", ".bill")
    p.wait_for_function(
        """() => [...document.querySelectorAll('.bill img.sheet')].length===2 &&
      [...document.querySelectorAll('.bill img.sheet')].every(i=>i.naturalWidth===1152)"""
    )
    assert (
        p.locator(".bill .pfp").first.evaluate("e=>getComputedStyle(e).borderRadius")
        == "50%"
    )
    assert p.locator(".bill").evaluate(
        "e=>getComputedStyle(e).backgroundImage.includes('arena.webp')"
    )
    p.evaluate(
        "Promise.all([...document.querySelectorAll('.bill img')].map(i=>i.decode()))"
    )
    if os.getenv("SCREEN"):
        p.evaluate("document.fonts.ready")
        p.screenshot(path=os.environ["SCREEN"])
    p.get_by_text("Fight center", exact=True).click()
    p.locator(".scoreboard").wait_for()
    p.get_by_label("Search fighters and events").fill("khabib")
    p.locator(".suggest a").first.wait_for()
    p.get_by_label("Search fighters and events").press("Enter")
    p.get_by_label("Published ranking date").wait_for()
    p.get_by_label("Analytics period").select_option("3")
    assert p.locator(".trail a").count() == 13
    p.get_by_role("button", name="Dark").click()
    assert p.locator("html").get_attribute("class") == "night"
    visit("/titles", ".cardline")
    p.get_by_label("Search title fighters").fill("khabib")
    assert p.locator(".cardline").count() == 4
    visit("/map", ".atlas")
    p.get_by_role("combobox", name="Host").select_option("Brazil")
    assert p.locator(".cardline").count() > 0
    p.get_by_role("button", name="Light", exact=False).first.click()
    visit("/history/fighters", ".entry")
    p.get_by_label("Search archive").fill("khabib")
    p.locator(".entry").filter(has_text="Khabib Nurmagomedov").click()
    p.locator("article.entry").first.wait_for()
    assert p.locator("article.entry").count() == 13
    assert p.locator(".trend").count() == 5
    p.get_by_label("Performance").select_option("td")
    p.locator(".trends select").last.select_option(label="All bouts")
    assert p.locator(".trend").count() == 13
    assert p.locator(".trend b").first.inner_text() != "—"
    p.get_by_text("Save fighter", exact=True).click()
    p.get_by_text("Create an account").click()
    p.get_by_label("Username").fill("reader_" + secrets.token_hex(4))
    p.locator("input[type=password]").fill(secrets.token_hex(16))
    p.locator("button[type=submit]").click()
    p.get_by_role("heading", name="Saved fighters",exact=True).wait_for()
    visit("/history/fighters/khabib-nurmagomedov", "article")
    p.get_by_text("Save fighter", exact=True).click()
    p.get_by_role("button", name="Saved", exact=True).wait_for()
    visit("/account", ".cardline")
    p.get_by_role("heading",name="Notifications").first.wait_for()
    p.get_by_text("Khabib Nurmagomedov", exact=True).click()
    p.locator("article.entry").first.get_by_text("Stats", exact=True).click()
    p.get_by_text("Round 1", exact=True).click()
    p.get_by_text("23 / 60", exact=True).first.wait_for()
    p.get_by_text("Compare UFC records", exact=False).click()
    p.get_by_text("Previous meetings").wait_for()
    assert p.locator(".radar polygon[stroke-width]").count() == 2
    p.locator(".radar button").nth(1).click()
    assert p.locator(".radar polygon[stroke-width]").count() == 1
    visit("/rankings", ".cardline")
    data = json.loads((Path(__file__).resolve().parents[1] / "frontend/app/rankings.json").read_text(encoding="utf8"))
    for system in ("media", "meta"):
        p.get_by_label("Ranking system").select_option(system)
        for title, rows in data[system]["lists"].items():
            gender = "Women" if title.startswith("Women's") else "Men"
            p.get_by_role("button", name=gender, exact=True).click()
            p.get_by_label("Division", exact=True).select_option(value=title)
            cards = p.locator(".cardline")
            assert cards.count() == len(rows)
            assert cards.evaluate_all("els => els.map(e => e.pathname.split('/').pop())") == [r["id"] for r in rows]
            assert cards.locator(".rank-no").all_text_contents() == [str(r["rank"]) for r in rows]
    name = cards.nth(10).locator("strong > span:last-child").evaluate("e => e.firstChild.textContent")
    p.get_by_label("Find a ranked fighter").fill(name)
    assert cards.first.locator(".rank-no").inner_text() == str(rows[10]["rank"])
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
        ("/titles", ".cardline"),
        ("/map", ".atlas"),
        ("/news", ".story"),
        ("/schedule", ".fixture"),
        ("/account", ".cardline"),
    ]:
        visit(path, sel)
    visit("/credits", ".story")
    p.get_by_label("Find a fighter").fill("Conor McGregor")
    assert p.locator(".story").count() == 1
    visit("/history/events", ".poster")
    assert p.locator(".poster").count() == 20
    assert p.locator(".poster .pfp").count() == 40
    p.locator(".poster").first.click()
    p.locator(".event-title").wait_for()
    assert p.locator(".event-title .pfp").count() == 2
    assert p.locator("article").first.locator(".pfp").count() == 2
    assert not errors, errors
    b.close()
