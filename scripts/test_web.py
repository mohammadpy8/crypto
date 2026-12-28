"""Smoke-test the Vercel build on a local server or a deployed URL."""
import sys
from playwright.sync_api import sync_playwright

url = sys.argv[1] if len(sys.argv)>1 else 'http://127.0.0.1:8765/'
with sync_playwright() as pw:
    browser = pw.chromium.launch(channel='chrome',headless=True)
    for width in [1380,390]:
        p=browser.new_page(viewport={'width':width,'height':900})
        errors=[]
        p.on('pageerror',lambda e: errors.append(str(e)))
        p.goto(url)
        p.locator('#price svg').first.wait_for()
        assert '76,673.37' in p.inner_text('main')
        for idx,selector in enumerate(['#candle','#k','#score','#trend','details','article'],1):
            p.locator('nav button').nth(idx).click()
            p.locator(selector).first.wait_for()
            if idx==2:
                assert '64,393.55' in p.inner_text('main')
                p.select_option('#k','15')
                assert '61,818.71' in p.inner_text('main')
                p.select_option('#distance',index=1)
                p.select_option('#weight',index=1)
            if idx==3:
                p.select_option('#period',index=1)
                p.locator('#actual svg').first.wait_for()
                p.select_option('#task',index=1)
                assert '49.37%' in p.inner_text('main')
            if idx==4:
                assert 'هنوز مشخص نشده' in p.inner_text('main')
                p.select_option('#date',index=1)
                assert 'هنوز مشخص نشده' not in p.inner_text('main')
            assert p.evaluate('document.documentElement.scrollWidth <= window.innerWidth'),idx
            assert not errors,errors
        print(width,'OK',flush=True)
        p.close()
    browser.close()
