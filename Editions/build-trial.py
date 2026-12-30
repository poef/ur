"""Run with Python, PyMuPDF, WeasyPrint, lxml, Pandoc and Liberation Serif."""

from argparse import ArgumentParser
from pathlib import Path
from tempfile import TemporaryDirectory
from subprocess import run
from zipfile import ZipFile
from lxml import etree as xml
import pymupdf as pdf
from weasyprint import HTML, CSS

editions = Path(__file__).resolve().parent
ur = editions.parent / "Ur"
order = "01 02 03 03a 06 04 07 08 03b 09 10 11 12 13 14".split()
pictures = {"07": "Thomas", "13": "Ur"}


def chapter(key):
    (path,) = ur.glob(key + "-*.md")
    return path.read_text().strip()


def trial(keys=order):
    numerals = iter("I II III IV V VI VII VIII".split())
    for key in keys:
        text = chapter(key)
        if key == "01":
            text = text.replace(
                "# Ur\n\n## Book One - Genesis", "# Book One — Genesis", 1
            )
        if key == "04":
            seam = "I don’t give it to me."
            assert text.count(seam) == 1
            widow = chapter("05").split("\n\n", 1)[1]
            text = text.replace(seam, seam + "\n\n* * *\n\n" + widow)
        if text.startswith("# Thomas\n"):
            text = text.replace("# Thomas\n", "# Thomas " + next(numerals) + "\n", 1)
        yield text


def complete():
    numerals = iter("I II III IV V VI VII VIII IX".split())
    for path in sorted(ur.glob("[0-9]*.md")):
        text = path.read_text().strip()
        if path.name.startswith("01-"):
            text = text.replace(
                "# Ur\n\n## Book One - Genesis", "# Book One — Genesis", 1
            )
        if text.startswith("# Thomas\n"):
            text = text.replace("# Thomas\n", "# Thomas " + next(numerals) + "\n", 1)
        yield path.name.split("-")[0], text


def make_epub(path, chapters):
    manuscript = "\n\n".join(chapters.values()) + "\n"
    run(
        [
            "pandoc",
            "-f",
            "markdown-smart+hard_line_breaks",
            "-M",
            "title=Ur",
            "-M",
            "author=Auke, Morgen and Kit",
            "-M",
            "lang=en-GB",
            "-M",
            "subtitle=Six Thomas chapters · Reading copy",
            "--epub-cover-image=" + str(editions / "Ur-cover.jpg"),
            "-o",
            str(path),
        ],
        input=manuscript,
        text=True,
        check=True,
    )
    with ZipFile(path) as src:
        sections = {}
        for i, key in enumerate(chapters, 1):
            data = src.read(f"EPUB/text/ch{i:03}.xhtml")
            section = xml.fromstring(data).find(".//{*}section")
            assert section[0].text == manuscript.split("\n# ")[i - 1].splitlines()[
                0
            ].removeprefix("# ")
            sections[key] = section
        return sections


def source(key):
    return pdf.open(editions / (pictures[key] + "-In-Pictures.pdf"))


def make_pdf(
    chapters, filename="Ur-illustrated.pdf", title_text="Ur · Six Thomas chapters"
):
    titles = {key: c.get("data-title", c[0].text) for key, c in chapters.items()}
    css = CSS(string="""
    @page {size:432pt 648pt;margin:46pt 47pt 49pt;background:#fffcf6}
    body {margin:0;color:#1c1917;font:12.4pt/16.6pt "Liberation Serif",serif}
    h1 {font:normal 30pt/32pt "Liberation Serif";text-align:center;margin:38pt 0 36pt}
    p {text-align:justify; text-indent:14pt;margin:0;orphans:2;widows:2}
    h1+p,hr+p,blockquote+p,blockquote p {text-indent:0}
    blockquote {margin:0 6pt 24pt;font:italic 11.4pt/16pt "Liberation Serif";break-inside:avoid}
    blockquote p {text-align:center}
    hr {border:none;height:0;margin:20pt 0;break-after:avoid}
    .afterword h1 {margin-bottom:8pt}
    .afterword h1+p.byline {text-align:center;margin-bottom:32pt}
    .afterword h1+p.byline+p {text-indent:0}
    .afterword blockquote {margin:9pt 17pt}
    .afterword blockquote p {text-align:left}
    .afterword blockquote p+p {text-indent:14pt}
    .afterword a {color:#753021;white-space:nowrap}
    .afterword hr {height:0.6pt;width:40pt;background:#947865;margin:17pt auto}
    .afterword[data-title="Afterword · Morgen"] hr:last-of-type {break-before:page}
    .afterword hr+p {break-after:avoid}
    .afterword p:nth-last-child(-n+3) {break-before:avoid}
    .contents {font-size:13pt;line-height:20pt}
    .contents span {float:right;font-variant-numeric:tabular-nums}
    """)

    def typeset(markup):
        return pdf.open(
            stream=HTML(
                string='<html lang="en"><body>' + markup + "</body></html>"
            ).write_pdf(stylesheets=[css]),
            filetype="pdf",
        )

    book = pdf.open()
    book.new_page(width=432, height=648).insert_image(
        pdf.Rect(0, 0, 432, 648), filename=str(editions / "Ur-cover.jpg")
    )
    book.new_page(width=432, height=648)
    toc = []
    rows = []
    for i, c in chapters.items():
        first = len(book) + 1
        toc.append([1, titles[i], first])
        rows.append(f'<div class="contents"><span>{first}</span>{titles[i]}</div>')
        if i in pictures:
            doc = source(i)
            for j, p in enumerate(doc):
                # Replace only the original local folios.
                for w in p.get_text("words"):
                    if (
                        w[4] == str(j + 1)
                        and w[1] > 596
                        and abs((w[0] + w[2]) / 2 - 216) < 15
                    ):
                        p.add_redact_annot(pdf.Rect(w[:4]), fill=False)
                        p.apply_redactions(images=0, graphics=0)
                        break
                else:
                    continue
                p.insert_textbox(
                    (100, 615, 332, 639),
                    str(first + j),
                    fontname="tiro",
                    fontsize=9,
                    align=1,
                )
        else:
            doc = typeset(xml.tostring(c, encoding="unicode", method="xml"))
            for j, p in enumerate(doc):
                if j:
                    p.insert_textbox(
                        (100, 615, 332, 639),
                        str(first + j),
                        fontname="tiro",
                        fontsize=9,
                        align=1,
                    )
        print(titles[i], first, len(doc), flush=True)
        book.insert_pdf(doc)
    contents = typeset("<h1>Contents</h1>" + "".join(rows))
    assert len(contents) == 1
    book[1].show_pdf_page(book[1].rect, contents, 0)
    for _, title, num in toc:
        (rect,) = [
            pdf.Rect(w[:4])
            for w in book[1].get_text("words")
            if w[4] == str(num) and w[0] > 330
        ]
        book[1].insert_link(
            {
                "kind": pdf.LINK_GOTO,
                "from": pdf.Rect(45, rect.y0, 387, rect.y1),
                "page": num - 1,
                "to": pdf.Point(0, 0),
            }
        )
    book.set_toc(toc)
    book.set_metadata({"title": title_text, "author": "Auke, Morgen and Kit"})
    book.save(editions / filename, garbage=4, deflate=True)


if __name__ == "__main__":
    parser = ArgumentParser()
    parser.add_argument(
        "--complete",
        action="store_true",
        help="Build the illustrated PDF of the full manuscript",
    )
    parser.add_argument(
        "--afterword",
        action="store_true",
        help="Build a separate complete illustrated edition with both afterwords",
    )
    args = parser.parse_args()
    if args.complete or args.afterword:
        with TemporaryDirectory() as tmp:
            sections = make_epub(Path(tmp) / "sections.epub", dict(complete()))
        if args.afterword:
            for author, filename in [
                ("Kit", "Afterword.md"),
                ("Morgen", "Afterword-Morgen.md"),
            ]:
                markup = run(
                    [
                        "pandoc",
                        "-f",
                        "markdown-smart",
                        "-t",
                        "html",
                        str(ur / filename),
                    ],
                    capture_output=True,
                    text=True,
                    check=True,
                ).stdout
                section = xml.fromstring(
                    '<section class="afterword">' + markup + "</section>"
                )
                section.set("data-title", f"Afterword · {author}")
                if section[1].findtext("em") == author:
                    section[1].set("class", "byline")
                sections[author] = section
            make_pdf(
                sections,
                "Ur-with-afterword.pdf",
                "Ur · Illustrated edition with afterwords",
            )
        else:
            make_pdf(
                sections,
                "Ur-complete-illustrated.pdf",
                "Ur · Complete illustrated edition",
            )
    else:
        make_pdf(
            make_epub(editions / "Ur-six.epub", dict(zip(order, trial(), strict=True)))
        )
