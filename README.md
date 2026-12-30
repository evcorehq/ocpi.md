# OCPI in Markdown

The Open Charge Point Interface (OCPI) specification as Markdown, one file for each version.

| Version | File | Source tag |
| --- | --- | --- |
| 2.1.1 | [OCPI211.md](OCPI211.md) | [`2.1.1-d2`](https://github.com/ocpi/ocpi/tree/2.1.1-d2) |
| 2.2.1 | [OCPI221.md](OCPI221.md) | [`v2.2.1-d2`](https://github.com/ocpi/ocpi/tree/v2.2.1-d2) |
| 2.3.0 Edition 2 | [OCPI230.md](OCPI230.md) | [`v2.3.0-ed2`](https://github.com/ocpi/ocpi/tree/v2.3.0-ed2) |
| 2.3.0 Edition 2 with Payments | [OCPI230-payments.md](OCPI230-payments.md) | [`v2.3.0-ed2-payments`](https://github.com/ocpi/ocpi/tree/v2.3.0-ed2-payments) |
| 2.3.0 with Bookings | [OCPI230-bookings.md](OCPI230-bookings.md) | [`v2.3.0-bookings`](https://github.com/ocpi/ocpi/tree/v2.3.0-bookings) |

This is an unofficial copy. The official specification is published by the
[EVRoaming Foundation](https://evroaming.org/) in [ocpi/ocpi](https://github.com/ocpi/ocpi).

The text is that of the tags. The EVRoaming Foundation corrected some of it later: read
[CORRECTIONS.md](CORRECTIONS.md) before you implement a version.

## Website

<https://evcorehq.github.io/ocpi.md/> has the same text as HTML pages. CI publishes it from `main`.

To build it in `_site/`, run `scripts/build_site.py`.

## Files

- `OCPI*.md`: the specifications. They are generated, so do not edit them.
- `spec.d/`: the [unchanged sources](spec.d/README.md), with images and examples.
- `scripts/convert.py`: writes the `OCPI*.md` files from `spec.d/`.
- `scripts/test_spec.py`: compares the `OCPI*.md` files with `spec.d/`.
- `scripts/build_site.py` and `site/`: build the website. `scripts/test_site.py` tests its pages.

## Convert and test

You need Python 3.12 or later, [Asciidoctor](https://asciidoctor.org/) 2.0.26 and [Pandoc](https://pandoc.org/) 3.1.3.

```sh
scripts/convert.py
python3 -m unittest discover scripts
```

For each file, the tests check that:

- every word of the source is there, and no other word
- every class, field, type, cardinality, enum and enum value is there
- every internal link leads to a heading, and every image and example exists
- the file is what `scripts/convert.py` writes now

## What the conversion changes

- The chapters are in one file, in the order of the official PDF, with a new list of contents.
- Links between chapters lead to headings. A link to a table cell, paragraph or figure leads to the heading above it.
- In OCPI 2.1.1, links with a wrong section number lead to the section that their text names.

## Licence

The specification is copyright of its authors, as each file states. It is available under
[CC BY-ND 4.0](LICENSE.txt), which permits a change of format but not the sharing of a changed text.
So notes and corrections stay outside the `OCPI*.md` files.

The files in `scripts/` and `site/` have the [MIT licence](scripts/LICENSE).
