#!/usr/bin/env python3
"""Convert the OCPI sources in spec.d/ to one Markdown file for each version.

Usage: scripts/convert.py

The conversion changes the format only, never the words. OCPI 2.1.1 is
Markdown already: its chapters are joined, and headings, links and image paths
are adapted to the single file. The later versions are AsciiDoc: Asciidoctor
turns them into DocBook, and Pandoc turns that into Markdown.
"""

import re
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from xml.etree import ElementTree
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / "scripts"

# The order of the chapters is that of scripts/merge.pl and of
# releases/make_pdf.sh in ocpi/ocpi, which build the official PDF files.
CHAPTERS = [
    "copyright",
    "version_history",
    "introduction",
    "terminology",
    "topology",
    "transport_and_format",
    "status_codes",
    "version_information_endpoint",
    "credentials",
    "mod_locations",
    "mod_sessions",
    "mod_cdrs",
    "mod_invoice_reconciliation",
    "mod_tariffs",
    "mod_tokens",
    "mod_commands",
    "mod_charging_profiles",
    "mod_hub_client_info",
    "mod_payments",
    "mod_bookings",
    "types",
    "changelog",
]

# Name of the output file, folder in spec.d/, tag in ocpi/ocpi, title.
VERSIONS = [
    ("OCPI211.md", "2.1.1", "2.1.1-d2", "OCPI 2.1.1-d2"),
    ("OCPI221.md", "2.2.1", "v2.2.1-d2", "OCPI 2.2.1-d2"),
    ("OCPI230.md", "2.3.0", "v2.3.0-ed2", "OCPI 2.3.0 Edition 2"),
    (
        "OCPI230-payments.md",
        "2.3.0-payments",
        "v2.3.0-ed2-payments",
        "OCPI 2.3.0 Edition 2 with the Payments module",
    ),
    (
        "OCPI230-bookings.md",
        "2.3.0-bookings",
        "v2.3.0-bookings",
        "OCPI 2.3.0 with the Bookings module",
    ),
]

NOTICE = """\
# {title}: Open Charge Point Interface

> Unofficial copy in Markdown of the OCPI specification of the EVRoaming
> Foundation. Only the format differs from the source: the tag
> [`{tag}`](https://github.com/ocpi/ocpi/tree/{tag}) of `ocpi/ocpi`.
> License: [CC BY-ND 4.0](https://creativecommons.org/licenses/by-nd/4.0/).
> `scripts/convert.py` writes this file, so do not edit it.

"""

FENCE = re.compile(r"^\s*(```|~~~)")
HEADING = re.compile(r"^(#{1,6})\s+(.*?)\s*#*\s*$")


def slug(text, used):
    """Return the anchor that GitHub gives to a heading."""
    text = re.sub(r"!?\[([^\]]*)\]\([^)]*\)", r"\1", text)
    text = re.sub(r"<[^>]+>", "", text)
    text = re.sub(r"(?<![A-Za-z0-9])_+|_+(?![A-Za-z0-9])", "", text)
    base = re.sub(r"[^\w\- ]", "", text.strip().lower()).replace(" ", "-")
    count = used.get(base, 0)
    used[base] = count + 1
    return f"{base}-{count}" if count else base


def outside_fences(lines):
    """Yield each line, and whether it is outside a code block."""
    fenced = False
    for line in lines:
        if FENCE.match(line):
            fenced = not fenced
            yield line, False
        else:
            yield line, not fenced


def join_markdown(source, title):
    """Join the Markdown chapters of OCPI 2.1.1."""
    chapters = {}
    for name in CHAPTERS:
        path = source / f"{name}.md"
        if path.exists():
            chapters[name] = path.read_text(encoding="utf-8").splitlines()

    # First find the anchor of each heading in its own file and in the output.
    used = {}
    slug(f"{title}: Open Charge Point Interface", used)
    anchors = {}
    for name, lines in chapters.items():
        local = {}
        for line, text in outside_fences(lines):
            match = HEADING.match(line) if text else None
            if match:
                old = slug(match[2], local)
                new = slug(match[2], used)
                anchors[name, old] = new
                anchors.setdefault((name, ""), new)

    def link(name):
        def replace(match):
            target, _, anchor = match[1].partition("#")
            if re.match(r"[a-z]+:", match[1]):
                return match[0]
            if (source / target).is_file() and not target.endswith(".md"):
                return f"](spec.d/{source.name}/{target})"
            if target and not anchor and not target.endswith(".md"):
                target, anchor = "", target  # The source forgot the "#".
            chapter = target.removesuffix(".md") if target else name
            if chapter not in chapters:
                chapter += "s"  # mod_command.md does not exist.
            new = anchors.get((chapter, anchor))
            if new is None:
                # The source has the wrong section number. Find the title.
                title = re.sub(r"^(\d+|xx)-", "", anchor)
                same = [
                    value for (file, old), value in anchors.items()
                    if file == chapter and re.sub(r"^\d+-", "", old) == title
                ]
                new = same[0] if len(same) == 1 else anchors[chapter, ""]
                wrong.append(f"{name}.md: wrong link {match[1]}, now #{new}")
            return f"](#{new})"

        return replace

    wrong = []
    out = []
    for name, lines in chapters.items():
        for line, text in outside_fences(lines):
            if text:
                line = re.sub(r"\]\(([^)\s]+)\)", link(name), line)
                if HEADING.match(line):
                    line = "#" + line
            out.append(line)
        out.append("")
    return "\n".join(out), wrong


def contents(text):
    """Return a list of links to the chapters and their sections."""
    used, items = {}, []
    for line, plain in outside_fences(text.splitlines()):
        match = HEADING.match(line) if plain else None
        if match:
            anchor = slug(match[2], used)
            if len(match[1]) in (2, 3):
                label = re.sub(r"!?\[([^\]]*)\]\([^)]*\)", r"\1", match[2])
                items.append(f"{'  ' * (len(match[1]) - 2)}- [{label}](#{anchor})")
    return "\n".join(items) + "\n"


def merge_asciidoc(source, work):
    """Join the AsciiDoc chapters of OCPI 2.2.1 and later."""
    layout = (source / "pdf_layout.asciidoc").read_text(encoding="utf-8")
    parts = [line for line in layout.splitlines() if re.match(r":(year|protocol_version):", line)]
    parts = ["= OCPI", *parts, ""]
    for name in CHAPTERS:
        path = source / f"{name}.asciidoc"
        if path.exists():
            text = path.read_text(encoding="utf-8")
            # "<<types.asciidoc#types_url_type,URL>>" points into this file.
            text = re.sub(r"\b(\w+)\.asciidoc#", "", text)
            # The section numbers of the PDF are not part of the text.
            text = re.sub(r"^:numbered:\s*$", "", text, flags=re.M)
            parts += [text, ""]
    merged = work / "merged.adoc"
    merged.write_text("\n".join(parts), encoding="utf-8")
    return merged


def resolve_references(docbook):
    """Write out the references that Pandoc would lose.

    An id of a paragraph, figure or cell becomes the id of its section, because
    Markdown has targets at headings only. A reference without text gets the
    title of its target: Pandoc drops titles that have markup.
    """
    ids = {}

    def visit(element, section):
        anchor = element.get("{http://www.w3.org/XML/1998/namespace}id")
        if element.tag.endswith(("}section", "}chapter")):
            section = anchor
        if anchor:
            title = element.find("{http://docbook.org/ns/docbook}title")
            text = "" if title is None else "".join(title.itertext())
            ids[anchor] = section or anchor, escape(text)
        for child in element:
            visit(child, section)

    visit(ElementTree.fromstring(docbook), None)

    def reference(match):
        section, title = ids[match[1]]
        return f'<link linkend="{section}">{title}</link>'

    docbook = re.sub(r'<xref linkend="([^"]*)"/>', reference, docbook)
    return re.sub(r'linkend="([^"]*)"', lambda m: f'linkend="{ids[m[1]][0]}"', docbook)


def convert_asciidoc(source, work):
    """Convert the joined AsciiDoc chapters."""
    merged = merge_asciidoc(source, work)
    docbook = work / "merged.xml"
    log = subprocess.run(
        ["asciidoctor", "--safe-mode", "unsafe", "--backend", "docbook5",
         "--base-dir", source, "--out-file", docbook, merged],
        check=True, capture_output=True, text=True,
    ).stderr
    text = resolve_references(docbook.read_text(encoding="utf-8"))
    docbook.write_text(text, encoding="utf-8")
    markdown = subprocess.run(
        ["pandoc", "--from", "docbook", "--to", "gfm", "--wrap", "none",
         "--shift-heading-level-by", "1", "--lua-filter", SCRIPTS / "links.lua",
         "--metadata", f"images=spec.d/{source.name}/", docbook],
        check=True, capture_output=True, text=True,
    )
    return markdown.stdout, (log + markdown.stderr).splitlines()


def build(version):
    """Return the name, the text and the warnings of one output file."""
    name, folder, tag, title = version
    source = ROOT / "spec.d" / folder
    if (source / "types.md").exists():
        text, warnings = join_markdown(source, title)
    else:
        with tempfile.TemporaryDirectory() as work:
            text, warnings = convert_asciidoc(source, Path(work))
    text = re.sub(r"[ \t]+\n", "\n", text).rstrip("\n") + "\n"
    text = NOTICE.format(title=title, tag=tag) + contents(text) + "\n" + text
    return name, text, warnings


def main():
    with ThreadPoolExecutor() as pool:
        for name, text, warnings in pool.map(build, VERSIONS):
            (ROOT / name).write_text(text, encoding="utf-8")
            for warning in warnings:
                print(f"{name}: {warning}", file=sys.stderr)


if __name__ == "__main__":
    main()
