"""Check the pages of the website. Needs pandoc."""

import re
import tempfile
import unittest
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote

import build_site
import convert
from test_spec import Page, markdown_page


class Links(HTMLParser):
    """The ids, and the targets of links, images, styles and scripts."""

    def __init__(self, text):
        super().__init__()
        self.ids, self.targets = [], set()
        self.feed(text)

    def handle_starttag(self, tag, attrs):
        for name, value in attrs:
            if name == "id":
                self.ids.append(value)
            elif name in ("href", "src"):
                self.targets.add(value)


class TestSite(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        folder = tempfile.TemporaryDirectory()
        cls.addClassCleanup(folder.cleanup)
        cls.out = Path(folder.name) / "site"
        build_site.build(cls.out)
        cls.html = {p.name: p.read_text(encoding="utf-8") for p in cls.out.glob("*.html")}
        cls.links = {name: Links(text) for name, text in cls.html.items()}

    def test_every_page_exists(self):
        pages = {page for _, page, _, _ in build_site.PAGES}
        self.assertEqual(set(self.html), pages | {"404.html"})

    def test_ids_are_unique(self):
        for name, links in self.links.items():
            with self.subTest(name):
                self.assertEqual(len(links.ids), len(set(links.ids)))

    def test_targets_exist(self):
        for name, links in self.links.items():
            for target in links.targets:
                if re.match(r"[a-z]+:", target):
                    continue
                path, _, anchor = unquote(target).partition("#")
                path = path.removeprefix("/ocpi.md/") or name
                with self.subTest(page=name, target=target):
                    self.assertTrue((self.out / path).is_file())
                    if anchor:
                        self.assertIn(anchor, self.links[path].ids)

    def test_pages_load_nothing_from_other_sites(self):
        loads = r'<(?:script|img|iframe)[^>]*src="http|<link rel="(?:stylesheet|icon)[^>]*href="http'
        for name, text in self.html.items():
            with self.subTest(name):
                self.assertIsNone(re.search(loads, text))

    def test_pages_have_all_words(self):
        for name, _, _, _ in convert.VERSIONS:
            with self.subTest(name):
                text = (convert.ROOT / name).read_text(encoding="utf-8")
                page = self.html[name.lower().replace(".md", ".html")]
                main = re.search(r"<main>(.*)</main>", page, re.S)[1]
                self.assertEqual(Page(main).word_counts(),
                                 markdown_page(text).word_counts())

    def test_sitemap_lists_every_page(self):
        sitemap = (self.out / "sitemap.xml").read_text(encoding="utf-8")
        self.assertEqual(sitemap.count("<loc>"), len(build_site.PAGES))
        self.assertNotIn("404", sitemap)
