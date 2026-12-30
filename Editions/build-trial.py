"""Run with Python, PyMuPDF, WeasyPrint, lxml, Pandoc and Liberation Serif."""

from pathlib import Path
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


def trial():
    numerals = iter("I II III IV V VI".split())
    for key in order:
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


def make_epub():
    path = editions / "Ur-six.epub"
    manuscript = "\n\n".join(trial()) + "\n"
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
        for i, key in enumerate(order, 1):
            data = src.read(f"EPUB/text/ch{i:03}.xhtml")
            section = xml.fromstring(data).find(".//{*}section")
            assert section[0].text == manuscript.split("\n# ")[i - 1].splitlines()[
                0
            ].removeprefix("# ")
            sections[key] = section
        return sections


def source(key):
    return pdf.open(editions / (pictures[key] + "-In-Pictures.pdf"))


def make_pdf(chapters):
    titles = {key: c[0].text for key, c in chapters.items()}
    css = CSS(string="""
    @page {size:432pt 648pt;margin:46pt 47pt 49pt;background:#fffcf6}
    body {margin:0;color:#1c1917;font:12.4pt/16.6pt "Liberation Serif",serif}
    h1 {font:normal 30pt/32pt "Liberation Serif";text-align:center;margin:38pt 0 36pt}
    p {text-align:justify; text-indent:14pt;margin:0;orphans:2;widows:2}
    h1+p,hr+p,blockquote+p,blockquote p {text-indent:0}
    blockquote {margin:0 6pt 24pt;font:italic 11.4pt/16pt "Liberation Serif";break-inside:avoid}
    blockquote p {text-align:center}
    hr {border:none;height:0;margin:20pt 0;break-after:avoid}
    .contents {font-size:13pt;line-height:24pt}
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
    book.set_metadata(
        {"title": "Ur · Six Thomas chapters", "author": "Auke, Morgen and Kit"}
    )
    book.save(editions / "Ur-illustrated.pdf", garbage=4, deflate=True)


if __name__ == "__main__":
    make_pdf(make_epub())
