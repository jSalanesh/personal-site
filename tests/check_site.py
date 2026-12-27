"""Validate the static site; add --browser for optional Playwright checks.

Usage:
    python tests/check_site.py
    python tests/check_site.py --browser

Browser checks need `pip install playwright` and `playwright install chromium`.
They start and stop their own local HTTP server.
"""

import argparse
from functools import partial
from html.parser import HTMLParser
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
from urllib.parse import unquote, urlsplit


ROOT = Path(__file__).resolve().parent.parent
PAGES = ["index.html", "about.html", "services.html", "portfolio.html", "contact.html"]
VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link",
        "meta", "param", "source", "track", "wbr"}


class Document(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.elements = []
        self.stack = []
        self.errors = []
        self.ids = set()

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        self.elements.append((tag, attrs))
        if "id" in attrs:
            if attrs["id"] in self.ids:
                self.errors.append(f"Duplicate ID: {attrs['id']}")
            self.ids.add(attrs["id"])
        if tag not in VOID:
            self.stack.append(tag)

    def handle_endtag(self, tag):
        if not self.stack or self.stack[-1] != tag:
            self.errors.append(f"Unexpected closing tag: {tag}")
        else:
            self.stack.pop()

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag not in VOID:
            self.handle_endtag(tag)


def static_checks():
    documents = {}
    for name in PAGES:
        document = Document()
        document.feed((ROOT / name).read_text(encoding="utf-8"))
        assert not document.errors, f"{name}: {document.errors}"
        assert not document.stack, f"{name}: unclosed tags {document.stack}"
        for tag in ("h1", "main", "title"):
            assert sum(t == tag for t, _ in document.elements) == 1, f"{name}: expected one {tag}"
        assert any(t == "meta" and a.get("name") == "description" and a.get("content")
                   for t, a in document.elements), f"{name}: missing description"
        assert any(t == "meta" and a.get("name") == "theme-color" and a.get("content") == "#080c09"
                   for t, a in document.elements), f"{name}: inconsistent dark theme metadata"
        active = [a for _, a in document.elements if a.get("aria-current") == "page"]
        assert len(active) == 1 and active[0]["href"] == name, f"{name}: active navigation"
        level = 0
        for tag, _ in document.elements:
            if tag in ("h1", "h2", "h3", "h4", "h5", "h6"):
                next_level = int(tag[1])
                assert next_level <= level + 1, f"{name}: heading level skipped before {tag}"
                level = next_level
        documents[name] = document

    for name, document in documents.items():
        for tag, attrs in document.elements:
            if tag == "img":
                assert "alt" in attrs, f"{name}: missing image alt"
            for attr in ("href", "src"):
                value = attrs.get(attr)
                if not value:
                    continue
                url = urlsplit(value)
                if url.scheme or url.netloc:
                    continue
                target = (ROOT / unquote(url.path)) if url.path else (ROOT / name)
                assert target.is_file(), f"{name}: missing local target {value}"
                if url.fragment and target.name in documents:
                    assert unquote(url.fragment) in documents[target.name].ids, f"{name}: missing anchor {value}"
            if "aria-controls" in attrs:
                assert attrs["aria-controls"] in document.ids, f"{name}: invalid aria-controls"
    print(f"PASS: HTML structure, local links, images, metadata, landmarks and navigation ({len(PAGES)} pages)")

    portfolio = (ROOT / "portfolio.html").read_text(encoding="utf-8")
    featured = portfolio.split('id="preview-agent"', 1)[1].split("</section>", 1)[0]
    assert 'aria-labelledby="preview-agent-title"' in featured
    assert "Private repository" in portfolio
    assert 'href="contact.html"' in featured
    assert "github.com" not in featured, "Private project must not advertise a public source link"
    assert portfolio.index('id="preview-agent"') < portfolio.index("Selected personal projects")
    assert "Workflow illustration" in featured, "Distinguish the diagram from a real screenshot"
    assert any(t == "a" and a.get("href") == "portfolio.html#preview-agent"
               for t, a in documents["index.html"].elements), "Homepage must link to the featured case study"
    print("PASS: Featured case study, private-repository treatment and homepage handoff")

    for name, document in documents.items():
        assert any(t == "img" and a.get("src") == "pics/favicon.svg"
                   for t, a in document.elements), f"{name}: missing terminal brand mark"
    for name in ("about.html", "contact.html"):
        assert any(t == "a" and "drive.google.com/file/" in a.get("href", "")
                   for t, a in documents[name].elements), f"{name}: missing resume link"
    print("PASS: Shared terminal branding and preserved resume links")


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def browser_checks():
    from playwright.sync_api import expect, sync_playwright

    server = ThreadingHTTPServer(("127.0.0.1", 0), partial(QuietHandler, directory=str(ROOT)))
    thread = Thread(target=server.serve_forever, daemon=True)
    thread.start()
    base = f"http://127.0.0.1:{server.server_port}"
    try:
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch()
            context = browser.new_context(permissions=["clipboard-read", "clipboard-write"])
            page = context.new_page()
            errors = []
            page.on("pageerror", lambda error: errors.append(str(error)))
            for width in (320, 390, 768, 1024, 1440):
                page.set_viewport_size({"width": width, "height": 900})
                for name in PAGES:
                    response = page.goto(f"{base}/{name}")
                    assert response.status == 200, name
                    page.wait_for_function("document.fonts.status === 'loaded'", timeout=15000)
                    assert page.evaluate("getComputedStyle(document.documentElement).colorScheme") == "dark", f"{name}: missing dark color scheme"
                    assert page.evaluate("getComputedStyle(document.body).backgroundColor") == "rgb(8, 12, 9)", f"{name}: missing black background"
                    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), f"{name}: overflow at {width}px"
                    assert page.locator("h1").is_visible(), name
                    assert page.locator("main").is_visible(), name
                    assert "jpsala.com" not in page.locator("body").inner_text(), f"{name}: visible domain label"
                    assert "\u2014" not in page.locator("body").inner_text(), f"{name}: em dash in site copy"
                    assert "\u2014" not in page.title() and "\u2013" not in page.title(), f"{name}: dash in tab title"
                    broken = page.locator("img").evaluate_all(
                        """(images) => {
                            // decode() alone does not start off-screen lazy images.
                            images.forEach(image => { image.loading = 'eager'; });
                            return Promise.race([
                                Promise.all(images.map(image => image.decode()
                                    .then(() => null).catch(() => image.src)))
                                    .then(results => results.filter(Boolean)),
                                new Promise((_, reject) => setTimeout(
                                    () => reject(new Error('Image decoding timed out')), 15000))
                            ]);
                        }"""
                    )
                    assert not broken, f"{name}: broken images {broken}"
                    active = page.locator('.site-nav a[aria-current="page"]')
                    assert active.count() == 1 and active.get_attribute("href") == name
                    if name == "services.html":
                        markers = page.locator(".check-list li").evaluate_all(
                            """items => items.map(item => {
                                const marker = getComputedStyle(item, '::before');
                                return {
                                    content: marker.content,
                                    border: marker.borderRightWidth,
                                    top: parseFloat(marker.top),
                                    padding: parseFloat(getComputedStyle(item).paddingTop)
                                };
                            })"""
                        )
                        assert len(markers) == 12
                        assert all(marker["content"] == '""' and marker["border"] == "2px"
                                   and marker["top"] == marker["padding"] + 5
                                   for marker in markers), "Service checkmarks must be drawn and aligned"
                    if width <= 760:
                        toggle = page.get_by_role("button", name="Menu")
                        assert not page.locator(".site-nav").is_visible()
                        toggle.click()
                        assert toggle.get_attribute("aria-expanded") == "true"
                        assert page.locator(".site-nav").is_visible()
                        page.keyboard.press("Escape")
                        assert toggle.get_attribute("aria-expanded") == "false"
                        assert toggle.evaluate("(el) => el === document.activeElement")
                print(f"PASS: 5 pages at {width}px (layout, images, navigation, mobile menu)")

            page.goto(f"{base}/contact.html")
            page.get_by_role("button", name="Copy a message starter").click()
            expect(page.get_by_role("status")).to_contain_text("Copied.")
            assert "Hi Joseph" in page.evaluate("navigator.clipboard.readText()")
            print("PASS: Contact message copying")

            page.goto(f"{base}/portfolio.html")
            summary = page.locator("summary").first
            summary.click()
            assert page.locator("details").first.get_attribute("open") is not None
            summary.click()
            assert page.locator("details").first.get_attribute("open") is None
            featured = page.get_by_role("region", name="Preview Agent", exact=True)
            expect(featured.get_by_role("heading", name="Preview Agent", exact=True)).to_be_visible()
            expect(featured.get_by_role("link", name="Discuss your workflow")).to_have_attribute("href", "contact.html")
            expect(featured.locator(".workflow-stages > li")).to_have_count(4)
            print("PASS: Featured automation workflow and contact CTA")
            page.goto(f"{base}/index.html")
            tabs = page.get_by_role("tab")
            panels = page.get_by_role("tabpanel")
            expect(tabs).to_have_count(3)
            expect(panels).to_have_count(1)
            expect(page.locator("#panel-preview")).to_be_visible()
            page.get_by_role("tab", name="Workhelper", exact=True).click()
            expect(page.locator("#panel-helper")).to_be_visible()
            expect(page.locator("#panel-preview")).to_be_hidden()
            page.keyboard.press("ArrowRight")
            expect(page.get_by_role("tab", name="Image tools", exact=True)).to_be_focused()
            expect(page.locator("#panel-images")).to_be_visible()
            page.keyboard.press("ArrowRight")
            expect(tabs.first).to_be_focused()
            page.keyboard.press("End")
            expect(tabs.last).to_be_focused()
            page.keyboard.press("Home")
            expect(tabs.first).to_have_attribute("aria-selected", "true")
            print("PASS: Workflow tabs, panel visibility and keyboard navigation")

            page.get_by_role("link", name="Read the case study").click()
            expect(page).to_have_url(f"{base}/portfolio.html#preview-agent")
            expect(page.locator("#preview-agent-title")).to_be_visible()
            page.goto(f"{base}/portfolio.html")
            cards = page.locator("[data-project-category]:visible")
            expect(cards).to_have_count(4)
            for label, count in (("VA workflows", 1), ("Utilities", 2), ("Learning", 1), ("All builds", 4)):
                button = page.get_by_role("button", name=label, exact=True)
                button.click()
                expect(button).to_have_attribute("aria-pressed", "true")
                expect(cards).to_have_count(count)
                expect(page.get_by_role("status")).to_contain_text(str(count))
                expect(page.locator("#preview-agent")).to_be_visible()
            print("PASS: Personal-project filters and counts; featured case study stays available")

            page.keyboard.press("Control+Home")
            page.reload()
            page.keyboard.press("Tab")
            assert page.locator(".skip-link").evaluate("(el) => el === document.activeElement")
            page.keyboard.press("Enter")
            assert page.evaluate("location.hash") == "#main"
            print("PASS: Project details and keyboard skip link")

            no_js = browser.new_context(java_script_enabled=False, viewport={"width": 390, "height": 844})
            fallback = no_js.new_page()
            fallback.goto(f"{base}/contact.html")
            assert fallback.locator(".site-nav").is_visible()
            assert not fallback.locator("[data-copy-brief]").is_visible()
            assert fallback.locator('a[href*="linkedin.com"]').first.is_visible()
            fallback.goto(f"{base}/portfolio.html#preview-agent")
            assert fallback.locator("#preview-agent-title").is_visible()
            assert fallback.get_by_role("link", name="Discuss your workflow").is_visible()
            assert not fallback.locator(".project-toolbar").is_visible()
            assert fallback.locator("[data-project-category]:visible").count() == 4
            fallback.goto(f"{base}/index.html")
            assert not fallback.locator(".workflow-tabs").is_visible()
            assert fallback.locator(".terminal-panel:visible").count() == 3
            print("PASS: Navigation, contact, workflows and projects work without JavaScript")
            assert not errors, f"Browser errors: {errors}"
            browser.close()
    finally:
        server.shutdown()
        server.server_close()
        thread.join()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--browser", action="store_true")
    args = parser.parse_args()
    static_checks()
    if args.browser:
        browser_checks()
