"""Run the APK's bundled Vue pages in mobile Chromium without network access."""
from zipfile import ZipFile
from playwright.sync_api import sync_playwright
from urllib.parse import urlsplit
import os
import json
import gzip
import mimetypes

origin = "https://appassets.androidplatform.net/"
apk = ZipFile("Roundbook.apk")
assert apk.testzip() is None
assert "classes.dex" in apk.namelist()
overview = json.loads(gzip.decompress(apk.read("assets/data/overview.bin")))
print(overview["coverage"])


def assets(route):
    url = route.request.url
    if not url.startswith(origin):
        return route.abort()
    path = urlsplit(url).path.lstrip("/") or "index.html"
    route.fulfill(body=apk.read("assets/" + path),
                  content_type=mimetypes.guess_type(path)[0] or "application/octet-stream")


with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path=os.getenv("CHROMIUM"))
    page = browser.new_page(viewport={"width": 360, "height": 800}, has_touch=True, is_mobile=True)
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.route("**/*", assets)
    page.goto(origin)
    page.locator(".bill").wait_for()
    for name, selector in [("Events", ".fixture"), ("Ranks", ".rank-no"), ("Fighters", ".entry")]:
        page.locator(".phone").get_by_text(name, exact=True).tap()
        page.locator(selector).first.wait_for()
        assert page.evaluate("document.documentElement.scrollWidth<=innerWidth"), name
    page.locator(".entry").first.tap()
    page.locator(".resultDot").first.wait_for()
    page.get_by_text("Save fighter", exact=True).tap()
    page.get_by_role("button", name="Saved", exact=True).wait_for()
    page.reload()
    page.get_by_role("button", name="Saved", exact=True).wait_for()
    page.locator(".phone button").tap()
    page.locator("dialog").get_by_text("Fight atlas").tap()
    page.locator(".lab svg").wait_for()
    page.locator(".phone button").tap()
    page.locator("dialog").get_by_text("Fight lab").tap()
    page.locator(".insights .line").first.wait_for()
    page.get_by_role("button", name="Model report").tap()
    page.get_by_text("Historical winner predictions").wait_for()
    assert not errors, errors
    print("APK offline pages, mobile tabs, favorites and atlas passed")
    browser.close()
