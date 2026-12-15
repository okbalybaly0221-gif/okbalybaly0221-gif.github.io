#!/usr/bin/env python3
"""Capture preview screenshots of the static site.

Usage:
    python3 tools/shoot.py                 # serves the folder locally and shoots
    python3 tools/shoot.py https://...     # shoots a deployed site instead

Output: previews/{name}-desktop.png, previews/{name}-mobile.png,
plus per-page *-fold.png viewport shots and a console/network report.
"""
from __future__ import annotations

import functools
import http.server
import os
import socketserver
import sys
import threading
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "previews"
ONLY = {n.strip() for n in os.environ.get("SHOOT_ONLY", "").split(",") if n.strip()}
PAGES = [
    ("home", "/"),
    ("olive-young", "/posts/olive-young-korea-shopping-guide.html"),
    ("daiso", "/posts/daiso-korea-beauty-travel-finds.html"),
    ("myeongdong-seongsu", "/posts/myeongdong-vs-seongsu-kbeauty-shopping.html"),
    ("tax-refund", "/posts/korea-tax-refund-guide-tourists.html"),
    ("sunscreen", "/posts/best-korean-sunscreens-seoul-guide.html"),
    ("hongdae-gangnam-hannam", "/posts/hongdae-gangnam-hannam-kbeauty-shopping.html"),
    ("about", "/about.html"),
    ("contact", "/contact.html"),
    ("privacy", "/privacy-policy.html"),
    ("terms", "/terms.html"),
]


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):  # keep the test output readable
        pass


def serve() -> tuple[socketserver.TCPServer, str]:
    handler = functools.partial(QuietHandler, directory=str(ROOT))
    httpd = socketserver.TCPServer(("127.0.0.1", 0), handler)
    port = httpd.server_address[1]
    thread = threading.Thread(target=httpd.serve_forever, daemon=True)
    thread.start()
    return httpd, f"http://127.0.0.1:{port}"


def main() -> None:
    OUT.mkdir(exist_ok=True)
    server = None
    if len(sys.argv) > 1:
        base = sys.argv[1].rstrip("/")
    else:
        server, base = serve()

    problems: list[str] = []
    with sync_playwright() as p:
        browser = p.chromium.launch()
        for name, path in PAGES:
            if ONLY and name not in ONLY:
                continue
            for label, viewport in (("desktop", {"width": 1440, "height": 900}),
                                    ("mobile", {"width": 390, "height": 844})):
                page = browser.new_page(viewport=viewport, device_scale_factor=1)
                page.on("console", lambda msg: problems.append(f"console {msg.type}: {msg.text}")
                        if msg.type in ("error", "warning") else None)
                page.on("requestfailed", lambda req: problems.append(f"failed: {req.url} ({req.failure})"))
                page.on("response", lambda res: problems.append(f"http {res.status}: {res.url}")
                        if res.status >= 400 else None)
                page.goto(base + path, wait_until="networkidle", timeout=60000)
                page.wait_for_timeout(600)
                page.add_style_tag(content="html{scroll-behavior:auto !important}")
                # Scroll through the page so lazy-loaded images are fetched before capture.
                page.evaluate("""async () => {
                  const step = Math.round(window.innerHeight * 0.8);
                  for (let y = 0; y < document.body.scrollHeight; y += step) {
                    window.scrollTo({top: y, behavior: "instant"});
                    await new Promise(r => setTimeout(r, 90));
                  }
                  window.scrollTo(0, 0);
                  await new Promise(r => setTimeout(r, 400));
                  await Promise.all([...document.images].map(img => img.complete ? null : Promise.race([
                    new Promise(r => { img.onload = img.onerror = r; }),
                    new Promise(r => setTimeout(r, 2500))
                  ])));
                }""")
                page.wait_for_timeout(500)
                pending = page.evaluate("() => [...document.images].filter(i => !i.complete).map(i => i.currentSrc || i.src)")
                if pending:
                    problems.append(f"{name}-{label}: images not loaded {pending}")
                page.screenshot(path=str(OUT / f"{name}-{label}.png"), full_page=True)
                page.screenshot(path=str(OUT / f"{name}-{label}-fold.png"), full_page=False)
                page.close()

        # Interaction checks: filter + mobile menu + FAQ
        page = browser.new_page(viewport={"width": 1440, "height": 900})
        page.goto(base + "/", wait_until="networkidle")
        page.click("[data-filter='tax']")
        page.wait_for_timeout(300)
        visible = page.eval_on_selector_all(".card:not(.is-hidden)", "els => els.length")
        problems.append(f"filter check: {visible} cards visible for tax (expected 1)")
        page.screenshot(path=str(OUT / "home-filter-tax.png"), full_page=False)
        page.close()

        page = browser.new_page(viewport={"width": 390, "height": 844})
        page.goto(base + "/", wait_until="networkidle")
        page.click("[data-menu-toggle]")
        page.wait_for_timeout(300)
        problems.append("mobile menu open: " + str(page.is_visible("[data-mobile-nav].is-open")))
        page.screenshot(path=str(OUT / "home-mobile-menu.png"), full_page=False)
        page.close()

        browser.close()

    if server:
        server.shutdown()

    print("\n".join(sorted(set(problems))) or "No console, network or interaction problems.")
    print("Saved screenshots to", OUT)


if __name__ == "__main__":
    main()
