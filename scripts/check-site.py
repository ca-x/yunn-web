"""After npm run build: python -B scripts/check-site.py (Playwright + Chromium)."""

from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread

from playwright.sync_api import sync_playwright

DIST = Path(__file__).resolve().parents[1] / "dist"
BASE = "/yunn-web/"
WIDTHS = (320, 390, 680, 760, 768, 1024, 1360)
SHOTS = set("""pc-library pc-vinyl-collection pc-dark library playing dsp lyrics
    lyrics-desktop lyrics-versions lyrics-versions-web mini recognition
    recognition-listening recognition-result recognition-index dna online palettes palettes-classic palettes-mint radio radio-web radio-prism""".split())


class Site(SimpleHTTPRequestHandler):
    def translate_path(self, path):
        return super().translate_path("/" + path.removeprefix(BASE))

    def log_message(self, *args):
        pass


def check_viewer(page, shot, mouse):
    link = page.locator(f'a[data-shot="{shot}"]')
    href = link.get_attribute("href")
    assert href == f"{BASE}{shot}.webp", shot
    if mouse:
        link.click()
    else:
        link.focus()
        page.keyboard.press("Enter")
    dialog = page.locator("#viewer[open]")
    assert dialog.locator("button[autofocus]:focus").count(), shot
    assert dialog.locator("a").get_attribute("href").endswith(href)
    assert dialog.locator("img").evaluate("async img => {await img.decode(); return img.alt && img.naturalWidth > 0}")
    assert dialog.evaluate("""el => {
        const r = el.getBoundingClientRect();
        return r.left >= 0 && r.right <= innerWidth && r.top >= 0 && r.bottom <= innerHeight
            && el.scrollWidth <= el.clientWidth && !el.querySelector('.large');
    }"""), shot
    zoom = dialog.locator("[aria-pressed=false]")
    if mouse:
        zoom.click()
    else:
        zoom.press("Space")
    assert dialog.locator(".large").evaluate("el => el.scrollWidth >= el.clientWidth * 1.9"), shot
    if mouse:
        dialog.locator("button[autofocus]").click()
    else:
        page.keyboard.press("Escape")
    assert not dialog.count() and link.evaluate("el => el === document.activeElement"), shot


def check_page(browser, origin, lang, theme):
    ctx = browser.new_context(color_scheme=theme, permissions=["clipboard-read", "clipboard-write"],
                              reduced_motion="reduce" if theme == "dark" else "no-preference")
    # Exercise the snapshot price fallback without contacting any external services.
    ctx.route("https://**/*", lambda r: r.fulfill(status=503, headers={"Access-Control-Allow-Origin": "*"}))
    page = ctx.new_page()
    page.set_default_timeout(5000)
    errors = []
    page.on("pageerror", errors.append)
    en = lang == "en"
    page.goto(origin + BASE + ("en/" if en else ""))
    assert page.locator("html").get_attribute("lang") == lang
    assert page.locator("#quote").inner_text().startswith("Indicative prices" if en else "参考价")
    page.locator('a[href="#palettes"]').press('Enter')
    page.wait_for_url('**/#palettes')
    palettes = page.locator('#palettes').inner_text()
    assert '26' in palettes and ('Mountains & Seas' if en else '缤纷山海') in palettes
    gain = page.locator('#replaygain')
    assert gain.locator('h3').inner_text() == ('ReplayGain' if en else '回放增益')
    assert gain.locator('dt').all_inner_texts() == (['Off', 'Track', 'Album', 'Auto'] if en else ['关闭', '单曲', '专辑', '自动'])
    assert gain.locator('dd').count() == 4 and 'EBU R128' in gain.inner_text()
    page.locator('#dsp a[href="#replaygain"]').press('Enter')
    page.wait_for_url('**/#replaygain')
    assert page.evaluate('''() => Array.from(document.querySelectorAll('a[href^="#"]')).every(
        a => document.getElementById(a.hash.slice(1)))''')
    shots = page.locator("a[data-shot]").evaluate_all("links => links.map(a => a.dataset.shot)")
    assert len(shots) == len(SHOTS) and set(shots) == SHOTS, shots
    page.evaluate('''async () => {
        await Promise.all(Array.from(document.images, img => {img.loading='eager'; return img.decode()}));
        await document.fonts.ready;
    }''')
    for width in WIDTHS:
        print(lang, theme, width, flush=True)
        page.set_viewport_size({"width": width, "height": 760 if width < 1024 else 900})
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        for shot in shots:
            check_viewer(page, shot, width == 1360)
        page.locator(".shell button").click()
        assert page.evaluate("navigator.clipboard.readText()") == page.locator(".shell code").text_content()
        assert not errors, errors
    page.locator("nav a").last.click()
    page.wait_for_url(origin + BASE + ("" if en else "en/"))
    assert page.locator("html").get_attribute("lang") == ("zh-CN" if en else "en")
    ctx.close()


def main():
    if not (DIST / "index.html").is_file():
        raise SystemExit("Run npm run build first")
    with ThreadingHTTPServer(("127.0.0.1", 0), partial(Site, directory=DIST)) as server, sync_playwright() as pw:
        Thread(target=server.serve_forever, daemon=True).start()
        origin = f"http://127.0.0.1:{server.server_port}"
        browser = pw.chromium.launch()
        try:
            for lang in ("zh-CN", "en"):
                for theme in ("light", "dark"):
                    check_page(browser, origin, lang, theme)
            page = browser.new_page(java_script_enabled=False)
            for shot in ("recognition", "recognition-result", "radio", "radio-web", "palettes", "palettes-classic"):
                page.goto(origin + BASE)
                page.locator(f'a[data-shot="{shot}"]').click()
                page.wait_for_url(origin + BASE + shot + ".webp")
        finally:
            browser.close()
            server.shutdown()
    print(f"OK: {4 * len(WIDTHS)} configurations × {len(SHOTS)} screenshots; no-JS links")


if __name__ == "__main__":
    main()
