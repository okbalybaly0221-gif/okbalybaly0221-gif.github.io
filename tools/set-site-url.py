#!/usr/bin/env python3
"""Point the whole site at a new domain.

    python3 tools/set-site-url.py https://seoulbeautynote.com

Updates SITE_URL in tools/build.py, rewrites canonical / Open Graph / JSON-LD
URLs and sitemap.xml / robots.txt in the built files, and remembers the new
base in tools/siteurl.txt. Run tools/build.py afterwards if you also changed
content.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BUILD = ROOT / "tools" / "build.py"
TEXT_GLOB = ["*.html", "posts/*.html", "sitemap.xml", "robots.txt"]


def current_url() -> str:
    match = re.search(r'^SITE_URL = "([^"]+)"', BUILD.read_text(encoding="utf-8"), re.M)
    if not match:
        raise SystemExit("SITE_URL not found in tools/build.py")
    return match.group(1)


def main() -> None:
    if len(sys.argv) != 2 or not sys.argv[1].startswith(("http://", "https://")):
        raise SystemExit("Usage: python3 tools/set-site-url.py https://example.com")
    new = sys.argv[1].rstrip("/")
    old = current_url()

    build = BUILD.read_text(encoding="utf-8")
    BUILD.write_text(build.replace(f'SITE_URL = "{old}"', f'SITE_URL = "{new}"'), encoding="utf-8")

    changed = 0
    for pattern in TEXT_GLOB:
        for path in ROOT.glob(pattern):
            text = path.read_text(encoding="utf-8")
            if old in text:
                path.write_text(text.replace(old, new), encoding="utf-8")
                changed += 1

    (ROOT / "tools" / "siteurl.txt").write_text(new + "\n", encoding="utf-8")
    print(f"Site URL: {old} -> {new}")
    print(f"Updated {changed} files. Re-run tools/build.py if you change content later.")
    print("Remember to update the hits.sh site key in the footer if the domain changes.")


if __name__ == "__main__":
    main()
