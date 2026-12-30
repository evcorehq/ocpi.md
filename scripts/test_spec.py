"""Check that the Markdown files hold everything that the sources hold.

Run: python3 -m unittest discover scripts
Needs asciidoctor and pandoc, as convert.py does.
"""

import html
import re
import subprocess
import tempfile
import unittest
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path

import convert

ROOT = convert.ROOT

# Classes, fields, enums and enum values in the tables of each source.
SIZES = {
    "2.1.1": (34, 177, 23, 142),
    "2.2.1": (54, 294, 34, 233),
    "2.3.0": (59, 336, 39, 259),
}


# A cell starts at "|". In AsciiDoc, "a|" starts a cell that holds blocks.
CELL = re.compile(r"(?:\sa)?\|")


class Page(HTMLParser):
    """The headings, tables, links, images and words of an HTML page."""

    def __init__(self, text):
        super().__init__()
        self.sections = []  # [heading, rows]
        self.words = []
        self.targets, self.images = [], []
        self.text = None
        self.skip = 0
        self.feed(text)

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag in ("style", "script", "title"):
            self.skip += 1
        if re.fullmatch("h[1-6]", tag) or tag in ("td", "th"):
            self.text = ""
        elif tag == "tr" and self.sections:
            self.sections[-1][1].append([])
        elif tag == "a" and "href" in attrs:
            self.targets.append(attrs["href"])
        elif tag == "img":
            self.images.append(attrs["src"])
            self.handle_data(f"\n{attrs.get('alt', '')}\n")
        if tag in ("p", "br", "li", "td", "th", "div", "pre", "dt", "dd"):
            self.handle_data("\n")

    def handle_endtag(self, tag):
        if tag in ("style", "script", "title"):
            self.skip -= 1
        if re.fullmatch("h[1-6]", tag):
            self.sections.append([" ".join(self.text.split()), []])
            self.text = None
        elif tag in ("td", "th"):
            if self.sections and self.sections[-1][1]:
                self.sections[-1][1][-1].append(" ".join(self.text.split()))
            self.text = None
        if tag in ("p", "li", "td", "th", "div", "pre", "dt", "dd") or tag[0] == "h":
            self.handle_data("\n")

    def handle_data(self, data):
        if self.skip:
            return
        if self.text is not None:
            self.text += data
        self.words.append(data)

    def word_counts(self):
        text = "".join(self.words)
        for old, new in (("’", "'"), ("‘", "'"), ("“", '"'), ("”", '"'), ("…", "..."), ("\u200b", "")):
            text = text.replace(old, new)
        return Counter(text.split())


def markdown_page(text):
    page = subprocess.run(
        ["pandoc", "--from", "gfm", "--to", "html", "--no-highlight", "--wrap", "none"],
        input=text, check=True, capture_output=True, text=True,
    ).stdout
    return Page(page)


def asciidoc_page(source):
    """Render the AsciiDoc source without DocBook or Pandoc."""
    with tempfile.TemporaryDirectory() as work:
        merged = convert.merge_asciidoc(source, Path(work))
        page = subprocess.run(
            ["asciidoctor", "--safe-mode", "unsafe", "--backend", "html5",
             "--embedded", "--quiet", "--base-dir", source, "--out-file", "-",
             "--attribute", "table-caption!", "--attribute", "figure-caption!",
             "--attribute", "note-caption=NOTE:", merged],
            check=True, capture_output=True, text=True,
        ).stdout
    return Page(page)


def body(text):
    """Return the text of an output file without its notice and contents."""
    return re.split(r"\n\n(?!> |- )", text, maxsplit=1)[1]


def source_tables(folder):
    """Read the classes and enums from the tables of the raw sources."""
    classes, enums = Counter(), Counter()
    for path in sorted((ROOT / "spec.d" / folder).iterdir()):
        if path.suffix not in (".md", ".asciidoc") or path.stem not in convert.CHAPTERS:
            continue
        if path.stem in ("terminology", "changelog"):
            continue
        text = path.read_text(encoding="utf-8")
        text = re.sub(r"<<[^>]*?,(.*?)>>", r"\1", text)
        text = re.sub(r"\[\[.*?\]\]", "", text)
        text = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", text)
        for part in re.split(r"^(?=(?:#{2,6}|={2,6}) )", text, flags=re.M):
            heading = plain(re.sub(r"^[#=]+", "", part.split("\n")[0]))
            rows = [
                [plain(cell) for cell in CELL.split(html.unescape(line.strip().strip("|")))]
                for line in part.split("\n")
                if re.match(r"\|[^=]", line) and not re.match(r"\|[\s:\-|]+$", line)
            ]
            collect(heading, rows, classes, enums)
    return classes, enums


def output_tables(page):
    classes, enums = Counter(), Counter()
    for heading, rows in page.sections:
        collect(plain(heading), [[plain(c) for c in row] for row in rows], classes, enums)
    return classes, enums


def plain(text):
    text = text.strip()
    if text in ("*", "+", "?", "1"):
        return text
    return re.sub(r"[*_`\\\s]|\+$", "", text)


def collect(heading, rows, classes, enums):
    """Count each (heading, field, type, cardinality) and (heading, value)."""
    if re.search(r"(enum|OpenEnum)$", heading):
        for row in rows[1:]:
            enums[heading, row[0]] += 1
    elif re.search(r"(class|[Oo]bject)$", heading):
        for row in rows:
            if len(row) > 2 and re.fullmatch(r"[1?*+]", row[2]):
                classes[heading, row[0], row[1], row[2]] += 1


class Checks:
    """The checks of one output file. Each version is a test class."""

    maxDiff = None

    @classmethod
    def setUpClass(cls):
        cls.name, cls.folder, _, _ = cls.version
        cls.source = ROOT / "spec.d" / cls.folder
        cls.text = (ROOT / cls.name).read_text(encoding="utf-8")
        cls.page = markdown_page(cls.text)

    def test_links_have_a_heading(self):
        used = {}
        anchors = {
            convert.slug(match[2], used)
            for line, outside in convert.outside_fences(self.text.splitlines())
            if outside and (match := convert.HEADING.match(line))
        }
        links = {t[1:] for t in self.page.targets if t.startswith("#")}
        self.assertEqual(links - anchors, set())

    def test_files_exist(self):
        files = self.page.images + self.page.targets
        files = {f for f in files if not re.match(r"#|[a-z]+:", f)}
        self.assertTrue(self.page.images)
        self.assertEqual({f for f in files if not (ROOT / f).is_file()}, set())

    def test_tables_match_the_source(self):
        classes, enums = source_tables(self.folder)
        got_classes, got_enums = output_tables(self.page)
        self.assertEqual((classes - got_classes, got_classes - classes), (Counter(), Counter()))
        self.assertEqual((enums - got_enums, got_enums - enums), (Counter(), Counter()))
        if self.folder in SIZES:
            sizes = (
                len({key[0] for key in classes}), classes.total(),
                len({key[0] for key in enums}), enums.total(),
            )
            self.assertEqual(sizes, SIZES[self.folder])

    def test_words_match_the_source(self):
        want = Counter()
        if (self.source / "types.md").exists():
            for chapter in convert.CHAPTERS:
                path = self.source / f"{chapter}.md"
                if path.exists():
                    want += markdown_page(path.read_text(encoding="utf-8")).word_counts()
        else:
            want = asciidoc_page(self.source).word_counts()
        got = markdown_page(body(self.text)).word_counts()
        self.assertEqual((want - got, got - want), (Counter(), Counter()))

    def test_file_is_up_to_date(self):
        _, text, _ = convert.build(self.version)
        self.assertTrue(self.text == text, "run scripts/convert.py")


for _version in convert.VERSIONS:
    _class = "Test" + re.sub(r"\W", "", _version[0].removesuffix(".md"))
    globals()[_class] = type(_class, (Checks, unittest.TestCase), {"version": _version})


if __name__ == "__main__":
    unittest.main()
