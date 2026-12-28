"""Start Streamlit first at localhost:8501. Uses installed Chrome."""

from playwright.sync_api import sync_playwright
from pathlib import Path

out = Path("results/screenshots")
with sync_playwright() as pw:
    browser = pw.chromium.launch(channel="chrome", headless=True)
    page = browser.new_page(viewport=dict(width=1920, height=1080))
    page.set_default_timeout(45000)
    page.goto("http://127.0.0.1:8501")

    def ready():
        page.wait_for_timeout(1450)
        page.evaluate("document.fonts.ready")
        if page.locator("[data-testid=stException]").count():
            raise ValueError(
                page.locator("[data-testid=stException]").first.inner_text()
            )

    def snap(name, element=None):
        ready()
        (element if element is not None else page).screenshot(
            path=out / (name + ".png")
        )
        print(name, flush=True)

    def nav(text):
        page.get_by_role("button", name=text, exact=True).click()
        page.get_by_role("heading", name=text, exact=True).first.wait_for()
        ready()

    def choose(i, option):
        page.locator("[data-baseweb=select]").nth(i).click()
        page.get_by_role("option", name=option, exact=True).click()
        ready()

    plots = page.locator("[data-testid=stPlotlyChart]")
    plots.nth(1).wait_for()
    snap("dashboard")
    nav("کاوش داده‌ها")
    snap("dataset")
    snap("candles", plots.first)
    nav("آزمایشگاه KNN")
    snap("k3")
    choose(0, "15")
    snap("k15")
    snap("neighbors", page.locator("[data-testid=stDataFrame]").first)
    choose(1, "Manhattan")
    choose(2, "distance")
    page.get_by_text("استانداردسازی", exact=True).first.click()
    ready()
    page.get_by_text("جهت", exact=True).first.click()
    snap("weighted")
    nav("مقایسه مدل‌ها")
    page.get_by_text("آزمون نهایی", exact=True).first.click()
    snap("comparison")
    assert plots.count() == 2
    snap("actual", plots.nth(1))
    page.get_by_text("جهت", exact=True).first.click()
    ready()
    plots.nth(2).wait_for()
    snap("confusion", plots.nth(1))
    snap("roc", plots.nth(2))
    nav("پیش‌بینی")
    snap("prediction")
    page.locator("[data-baseweb=select]").nth(1).click()
    page.get_by_role("option").nth(1).click()
    snap("historical")
    nav("آموزش الگوریتم‌ها")
    snap("education")
    nav("درباره پروژه")
    snap("about")
    browser.close()
