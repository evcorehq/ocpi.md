#!/usr/bin/env python3
"""Build the website: one HTML page for each specification.

Usage: scripts/build_site.py [output folder, _site by default]
Needs pandoc.
"""

import re
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from convert import ROOT, VERSIONS

SITE = ROOT / "site"
URL = "https://evcorehq.github.io/ocpi.md/"
REPOSITORY = "https://github.com/evcorehq/ocpi.md/blob/main/"

# Source file, page, title, description.
PAGES = [
    (
        "site/index.md",
        "index.html",
        "OCPI specifications: OCPI 2.1.1, 2.2.1 and 2.3.0 as plain HTML",
        "Unofficial copy of the Open Charge Point Interface (OCPI) 2.1.1, 2.2.1 and 2.3.0"
        " specifications of the EVRoaming Foundation as plain, searchable HTML.",
    ),
    *(
        (
            name,
            name.lower().replace(".md", ".html"),
            f"{title} specification",
            f"Unofficial copy of the {title} specification of the EVRoaming Foundation"
            " as one plain HTML page.",
        )
        for name, _, _, title in VERSIONS
    ),
    (
        "CORRECTIONS.md",
        "corrections.html",
        "Corrections to the OCPI specifications",
        "What the EVRoaming Foundation corrected in OCPI 2.1.1, 2.2.1 and 2.3.0 after"
        " these versions were tagged.",
    ),
]


def render(source, page, title, *variables):
    options = [option for variable in variables for option in ("--variable", variable)]
    html = subprocess.run(
        ["pandoc", "--from", "gfm", "--to", "html5", "--standalone", "--section-divs",
         "--wrap", "none", "--no-highlight", "--template", SITE / "template.html",
         "--metadata", f"pagetitle={title}", "--variable", f"siteurl={URL}",
         *options, ROOT / source],
        check=True, capture_output=True, text=True,
    ).stdout
    return page, html


def build(out):
    shutil.rmtree(out, ignore_errors=True)
    shutil.copytree(SITE / "assets", out / "assets")
    for name in ("style.css", "notice.js"):
        shutil.copy(SITE / name, out / "assets")

    with ThreadPoolExecutor() as pool:
        jobs = [
            pool.submit(
                render, source, page, title, f"description={description}",
                f"canonical={URL}{page.removeprefix('index.html')}",
                f"source={REPOSITORY}{source}",
            )
            for source, page, title, description in PAGES
        ]
        # GitHub Pages serves 404.html for any missing path, so its links must
        # not depend on the path that was asked for.
        jobs.append(pool.submit(
            render, "site/404.md", "404.html", "Page not found",
            "description=This page does not exist.", "base=/ocpi.md/", "noindex=true",
        ))
        for job in jobs:
            page, html = job.result()
            (out / page).write_text(html, encoding="utf-8")
            for file in set(re.findall(r'(?:src|href)="(spec\.d/[^"#]+)', html)):
                (out / file).parent.mkdir(parents=True, exist_ok=True)
                shutil.copy(ROOT / file, out / file)

    urls = "".join(
        f"  <url><loc>{URL}{page.removeprefix('index.html')}</loc></url>\n"
        for _, page, _, _ in PAGES
    )
    (out / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        f"{urls}</urlset>\n",
        encoding="utf-8",
    )


if __name__ == "__main__":
    build(Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "_site")
