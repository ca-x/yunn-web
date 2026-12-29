"""After build, keep CNB_VERIFIED_VERSION unchanged: python scripts/check-docker.py X.Y.Z"""
import os
import sys
from pathlib import Path
from urllib.parse import urlsplit

from playwright.sync_api import expect, sync_playwright

version = sys.argv[1]
verified = os.getenv("CNB_VERIFIED_VERSION") == version
image = f"ghcr.io/ca-x/yunn-core:{version}"
mirror = f"docker.cnb.cool/dot-me/ca-x/yunn-core:{version}"
dist = Path(__file__).resolve().parents[1] / "dist"


def serve(route):
    url = urlsplit(route.request.url)
    if url.netloc != "localhost" or not url.path.startswith("/yunn-web/"):
        return route.abort()
    file = dist / url.path.removeprefix("/yunn-web/")
    if file.is_dir():
        file /= "index.html"
    return route.fulfill(path=file) if file.is_file() else route.abort()


with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path=os.getenv("CHROMIUM_PATH"))
    for lang in ("", "en/"):
        for width, theme in [(320, "light"), (1024, "dark")]:
            page = browser.new_page(viewport={"width": width, "height": 720}, color_scheme=theme,
                                    reduced_motion="reduce", permissions=["clipboard-write", "clipboard-read"])
            page.route("**/*", serve)
            if width == 1024:
                page.add_init_script("delete window.CommandEvent")
            page.goto("http://localhost/yunn-web/" + lang)
            label = "CNB (China mirror)" if lang else "国内镜像 CNB"
            assert ("docker.cnb.cool" in page.content()) == verified
            assert (label in page.content()) == verified
            row = page.locator(".shell")
            code = row.locator("#docker-command")
            expect(code).to_contain_text(image)
            expect(row.get_by_role("radio")).to_have_count(2 if verified else 0)
            if verified:
                row.get_by_role("radio", name="GHCR").press("ArrowRight")
                expect(row.get_by_role("radio", name=label)).to_be_checked()
                expect(code).to_contain_text(mirror)
            button = row.get_by_role("button", name="Copy" if lang else "复制")
            button.press("Enter")
            expect(row.get_by_role("status")).to_have_text("Copied" if lang else "已复制")
            assert page.evaluate("navigator.clipboard.readText()") == code.text_content()
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
            page.evaluate("Object.defineProperty(navigator, 'clipboard', {value: undefined, configurable: true})")
            button.press("Space")
            expect(row.get_by_role("status")).to_have_text("Copy manually" if lang else "请手动复制")
            assert page.evaluate("getSelection().toString()") == code.text_content()
            page.evaluate("delete navigator.clipboard")
            if verified:
                row.get_by_role("radio", name="GHCR").check()
                expect(code).to_contain_text(image)
            page.close()
    browser.close()
