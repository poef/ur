"""Build the definitive interactive Ur.html and its identical web copy.
Run with Python, lxml, PyMuPDF, Pillow and fonttools[woff]. No server or network is needed for reading.
"""

from pathlib import Path
from base64 import b64encode, b64decode
from argparse import ArgumentParser
from io import BytesIO
from PIL import Image
from fontTools.ttLib import TTFont
from zipfile import ZipFile

from lxml import html
import pymupdf as pdf
import re
import json
from runpy import run_path
from tempfile import TemporaryDirectory

here = Path(__file__).resolve().parent
root = here.parent
ed = root / "Editions"


def read(file):
    return (here / file).read_text()


def uri(data, mime="jpeg"):
    return "data:image/" + mime + ";base64," + b64encode(data).decode()


# Illustration page, manuscript line, description. Ranges of drawn narrative
# have a prose alternative using the original paragraphs.
thomas = [
    (3, 35, "Three photographs of the fountain. A second sun appears."),
    (4, 51, "Two men sit high above the water, looking out at a small sailing boat."),
    (11, 223, "A pen traces a line beside the great wheel of the mill."),
    (15, 339, "A drop hangs from the tip of a leaf above a winding river."),
    (20, 477, "A finger and thumb pinch a point of light in the spiral of a galaxy."),
    (25, 649, "Two men raise their wine glasses across a little range of mountains."),
    (26, 659, "Two men carry a table through the snow."),
    (
        27,
        683,
        "The red kettle. Thomas sits down in both places, four feet on the bench.",
    ),
    (28, 693, "A drop falls from a pierced leaf and turns into a point of light."),
    (29, 705, "Thomas loses the floor and falls backwards into the stars."),
    (30, 721, "Stars passing through the fingers of an open hand."),
    (31, 743, "The two suns winding round one another."),
    (32, 761, "A third sun arrives on the workshop floor."),
    (33, 785, "A boy lets go of his handlebars. Thomas rides the little red sun."),
    (34, 793, "A great breaking wave of light."),
    (
        35,
        819,
        "A wave of starlight above a finger pressing on a crack between floorboards.",
    ),
    (36, 833, "The different ways the little sun might go."),
    (37, 847, "Hands holding the ring of dust."),
    (38, 855, "A narrow ring of dust around the sun."),
    (39, 869, "A low view across the workshop floor between two stools."),
    (41, 917, "A finger finds a heel through a hole in a sock."),
    (42, 923, "Two men climb the stairs arm in arm."),
]
ur = [
    (2, 29, "A dark shape crosses the edge of a white sun in three steps."),
    (3, 55, "The dark curve passing over the sun."),
    (10, 211, "A thread of blue light curls through space."),
    (13, 275, "A star trailing a fine bright line."),
    (19, 407, "A kink in the line of light."),
    (21, 457, "Water running through a dark valley."),
    (24, 556, "Sunlight slanting through tall trees."),
    (25, 566, "A clear drop hanging from the river."),
    (26, 580, "Two streams of water reaching for one another."),
    (27, 588, "The little pool hanging in the air."),
    (28, 594, "A wave of blue and gold sweeps around the sun."),
    (29, 594, "The crest of the wave rolls past."),
    (30, 604, "A river running high in a golden sky."),
    (34, 682, "Water pours from a fallen tree in the sunlit wood."),
    (37, 752, "The same little brass engine. The dent is just past the top."),
    (44, 912, "A drop hangs from a slender twig in an opening among the leaves."),
    (
        51,
        1114,
        "The long blue spiral of the galaxy, with three points of light inside it.",
    ),
    (
        60,
        1416,
        "Three views from above, drawing back to reveal two cups of black coffee on saucers.",
    ),
]
transcripts = {27: 689, 29: 719, 33: 791, 36: 845, 37: 853, 41: 921}


def pictures(section, n):
    t = n == 7
    name = "Thomas" if t else "Ur"
    doc = pdf.open(ed / (name + "-In-Pictures.pdf"))
    lines = (
        (root / "Ur" / ("07-Thomas.md" if t else "13-Ur.md")).read_text().splitlines()
    )
    paras = list(section.findall("p"))

    def locate(i):
        needle = lines[i - 1].replace("*", "").strip()
        return next(x for x in paras if x.text_content().strip() == needle)

    for num, line, alt in (thomas if t else ur):
        page = doc[num - 1]
        bounds = pdf.Rect()
        for draw in page.get_drawings(extended=True):
            if draw["type"] == "clip":
                bounds |= draw["scissor"]
        full = bounds.is_empty
        if full:
            bounds = page.rect
        if not t and num == 37:
            src = uri((here / "ur-lit.svg").read_bytes(), "svg+xml")
            ratio = 690 / 440
        else:
            pix = page.get_pixmap(matrix=pdf.Matrix(2.5, 2.5), clip=bounds)
            src = encode(Image.frombytes("RGB", (pix.width, pix.height), pix.samples))
            ratio = pix.width / pix.height
        fig = html.Element(
            "figure",
            {"class": "plate" + (" full" if full else ""), "data-plate": str(num)},
        )
        fig.append(
            html.Element(
                "img",
                src=src,
                alt=alt,
                width="1080",
                height=str(round(1080 / ratio)),
                decoding="async",
                loading="lazy",
            )
        )
        target = locate(line)
        target.addprevious(fig)
        if t and num in transcripts:
            wrap = html.Element("div", {"class": "transcript"})
            last = locate(transcripts[num])
            fig.addnext(wrap)
            for x in list(section)[section.index(wrap) + 1 : section.index(last) + 1]:
                wrap.append(x)
    if t:
        start = section.index(locate(1021))
        stage = html.fragment_fromstring(read("engine.html"))
        norm = lambda s: " ".join(s.split())
        assert norm(" ".join(x.text_content() for x in list(section)[start:])) == norm(
            stage.get_element_by_id("words").text_content()
        )
        del section[start:]
        section.append(html.Element("div", id="engine-placeholder"))


def font_css():
    # Keep the OFL notice with the embedded typeface.
    css = read("book-font.css")
    old = re.search(r"data:font/ttf;base64,([^)]+)", css)
    face = TTFont(BytesIO(b64decode(old[1])), recalcTimestamp=False)
    face.flavor = "woff2"
    data = BytesIO()
    face.save(data)
    return css.replace(
        old[0], "data:font/woff2;base64," + b64encode(data.getvalue()).decode()
    ).replace('"truetype"', '"woff2"')


def encode(picture):
    data = BytesIO()
    picture.save(data, format="WEBP", quality=88, method=5)
    return uri(data.getvalue(), "webp")


def source_sections(full):
    with TemporaryDirectory() as tmp:
        path = ed / "Ur-six.epub"
        if full:
            builder = run_path(str(ed / "build-trial.py"))
            # The definitive edition has its own order, independent of the six-Thomas trial.
            keys = "01 02 03 03a 06 04 08 07 03b 09 10 11 12 13 14 15 16 17".split()
            assert set(keys) | {"05"} == {
                path.name.split("-")[0] for path in (root / "Ur").glob("[0-9]*.md")
            }
            text = dict(zip(keys, builder["trial"](keys), strict=True))
            for author, filename in [
                ("Kit", "Afterword.md"),
                ("Morgen", "Afterword-Morgen.md"),
            ]:
                text[author] = (
                    (root / "Ur" / filename)
                    .read_text()
                    .replace("# Afterword", "# Afterword — " + author, 1)
                )
            path = Path(tmp) / "complete.epub"
            builder["make_epub"](path, text)
        with ZipFile(path) as book:
            return [
                html.fromstring(
                    book.read(f"EPUB/text/ch{n:03}.xhtml").decode().split("\n", 1)[1]
                ).find(".//section")
                for n in range(1, (len(text) if full else 15) + 1)
            ]


def eyepiece(section):
    paras = section.findall("p")
    first = next(
        x
        for x in paras
        if x.text_content().startswith("I found I could see quite a long way under")
    )
    lunch = next(
        x
        for x in paras
        if x.text_content().startswith("We had lunch sitting on the floor")
    )
    lunch.set("id", "after-sussex")
    scene = read("../Experiments/Windows/Sussex.html")
    pages = json.loads(scene.split("const pages=", 1)[1].split(";", 1)[0])
    norm = lambda s: " ".join(s.split())
    actual = [
        norm(p.text_content())
        for page in pages
        for p in html.fragments_fromstring(page)
    ]
    assert actual == [
        norm(x.text_content()) for x in paras[paras.index(first) : paras.index(lunch)]
    ]
    first.addprevious(
        html.fragment_fromstring(
            '<div class="eyepiece js-only"><button class="btn" id="look" type="button">Look through the second eyepiece ↗</button></div>'
        )
    )
    return re.sub(
        r'<link rel="stylesheet".*?>',
        lambda m: "<style>" + font_css() + "</style>",
        scene,
        count=1,
    )


def build(full=True):
    sections = source_sections(full)
    toc = []
    chapters = []
    for n, c in enumerate(sections, 1):
        key = c.get("id")
        title = c[0].text_content()
        label, _, short = title.partition(" — ")
        if not short:
            label, short = "", title
        toc.append(
            f'<li><a href="#{key}" data-target="{key}"><span class="num">{n:02}</span><span class="t">{title}</span></a></li>'
        )
        c.remove(c[0])
        if full and title == "The Great Exhibition":
            scene = eyepiece(c)
        if title in ("Thomas III", "Ur"):
            pictures(c, 14 if title == "Ur" else 7)
        body = "".join(html.tostring(x, encoding="unicode") for x in c)
        body = body.replace('<div id="engine-placeholder"></div>', read("engine.html"))
        end = ""
        if n < len(sections):
            following = sections[n]
            end = f'<a class="next" href="#{following.get("id")}"><span class="small">Next chapter</span><span class="t">{following[0].text_content()} →</span></a>'
        chapters.append(
            f"""<section class="chapter" id="{key}" data-label="{label}" data-title="{short}" aria-labelledby="heading-{key}">
<header class="chapter-head"><p class="chapter-label">{label if not label.isdigit() else ""}</p><h2 id="heading-{key}">{short}</h2></header>
<div class="chapter-body">{body}</div><nav class="chapter-end">{end}</nav></section>"""
        )
    cover_art = Image.open(ed / "Ur-cover.jpg")
    cover_art.thumbnail((960, 1536), Image.Resampling.LANCZOS)
    cover = encode(cover_art)
    values = dict(
        BOOK_TITLE="Ur",
        FIRST_ID=sections[0].get("id"),
        TOC='<ol class="toc-list">' + "".join(toc) + "</ol>",
        COVER=f'<img class="cover-art" src="{cover}" alt="Ur by Auke, Morgen and Kit. In the beginning, God was alone. And it was not good.">',
        MASKS=read("plates.svg"),
        CSS=font_css() + "\n" + read("reader.css"),
        JS=read("reader.js") + "\n" + read("engine.js"),
        CHAPTERS="\n".join(chapters),
    )
    template = read("template.html")
    if full:
        values["CSS"] += read("sussex.css")
        values["JS"] = (
            values["JS"]
            .replace("ur:position", "ur:sussex2:position")
            .replace("ur:read", "ur:sussex2:read")
        )
        values["JS"] = read("sussex.js") + "\n" + values["JS"]
        values["SCENE"] = json.dumps(scene, ensure_ascii=False).replace("<", r"\u003c")
        template = template.replace(
            "<script>{{JS}}</script>",
            read("sussex-dialog.html") + "<script>{{JS}}</script>",
        )
        template = template.replace(
            "{{TOC}}",
            '{{TOC}}<button id="find-sussex" class="btn">The second eyepiece · Sussex</button>',
        )
    out = re.sub(r"{{(\w+)}}", lambda m: values[m[1]], template)
    assert out.count('id="stage"') == 1
    if not full:
        (ed / "Ur-six.html").write_text(out)
        return
    # Keep images embedded on the web too. A gifted copy must work offline.
    (ed / "Ur.html").write_text(out)
    (root / "www").mkdir(exist_ok=True)
    (root / "www" / "index.html").write_text(out)


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument(
        "--six", action="store_true", help="Build only the earlier six-Thomas edition"
    )
    mode.add_argument(
        "--sussex",
        action="store_true",
        help="Also write the former Ur-Sussex.html filename",
    )
    args = parser.parse_args()
    build(full=not args.six)
    if args.sussex:
        (ed / "Ur-Sussex.html").write_bytes((ed / "Ur.html").read_bytes())
