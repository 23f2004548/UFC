"""Smoke test the public archive build with no external network calls."""
import os
from pathlib import Path
from urllib.parse import urlsplit
from playwright.sync_api import sync_playwright

root = Path(os.environ.get('PUBLIC_DIR','cloud-dist')).resolve()
origin = 'https://test.example/'
def serve(route):
    url = route.request.url
    if not url.startswith(origin):
        return route.abort()
    key = urlsplit(url).path.lstrip('/') or 'index.html'
    if key.startswith('api/'):
        return route.fulfill(json={'user':None,'hidden':[],'edits':{},'mine':{},'votes':{},'closed':[],'table':[]})
    route.fulfill(path=root / key)

with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path=os.getenv('CHROMIUM'))
    for width in (360,1280):
        page=browser.new_page(viewport={'width':width,'height':800},service_workers='block')
        errors=[]
        page.on('pageerror',lambda error:errors.append(str(error)))
        page.set_default_timeout(6000)
        page.route('**/*',serve)
        page.goto(origin+'#/lab')
        page.locator('.line').first.wait_for()
        for tab in ['GOAT','Similar fighters','Model report','Camps','Fan league','Ask stats']:
            page.get_by_role('button',name=tab,exact=True).click()
            if tab=='Similar fighters':
                page.locator('.line').first.wait_for()
                assert page.locator('.line').count()==8
            if tab=='Ask stats':
                page.get_by_role('button',name='Ask',exact=True).click()
                page.get_by_text('Charles Oliveira · 17 submission wins').wait_for()
            assert page.evaluate('document.documentElement.scrollWidth<=innerWidth'),tab
        page.goto(origin+'#/schedule')
        page.get_by_text('No round reports published.').wait_for()
        page.goto(origin+'#/privacy')
        page.get_by_text('Privacy & data').wait_for()
        page.route('**/api/session',lambda r:r.fulfill(json={'user':{'admin':True,'cloud':True,'username':'Owner','favorites':[]},'hidden':[]}))
        page.route('**/api/metrics',lambda r:r.fulfill(json={'today':'2026-12-20','metrics':[{'day':'2026-12-20','kind':'view','total':123}],'backups':[]}))
        page.goto(origin+'#/admin')
        page.reload()
        page.get_by_text('Today’s snapshot is missing.',exact=False).wait_for()
        assert page.locator('.ops tbody tr').count()==7
        assert page.locator('.numbers strong').first.inner_text()=='123'
        assert page.locator('.ops').evaluate('e=>e.scrollWidth<=e.clientWidth'),width
        assert not errors,errors
        print(width,'passed')
        page.close()
