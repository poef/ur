"""Build one interactive edition of Ur and its identical web copy.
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
import csv
from subprocess import check_output
from html import escape
from runpy import run_path
from tempfile import TemporaryDirectory

here = Path(__file__).resolve().parent
root = here.parent
ed = root / "Editions"


def read(file):
    return (here / file).read_text()


def uri(data, mime="jpeg"):
    return "data:image/" + mime + ";base64," + b64encode(data).decode()


order = {
    "01": "book-one-genesis", "02": "thomas-i", "03": "book-two-exodus",
    "03a": "the-great-exhibition", "06": "book-four-numbers", "04": "thomas-ii",
    "08": "book-five-deuteronomy", "07": "thomas-iii", "03b": "thomas-iv",
    "09": "book-six-joshua", "10": "thomas-v", "11": "thomas-vi",
    "12": "book-seven-judges", "13": "ur", "14": "book-eight-ruth",
    "15": "thomas-vii", "16": "book-nine-samuel", "17": "thomas-viii",
}

translations = root / "Translations"
editions = {
    "en": (ed / "Ur.html", len(order)),
    "nl": (translations / "Ur-nl-leesproef.html", len(order)),
    "fr": (translations / "Ur-fr.html", len(order)),
    "de": (translations / "Ur-de.html", len(order)),
    "es": (translations / "Ur-es.html", len(order)),
}


def table(path, lang, key="en"):
    with path.open() as stream:
        result = {}
        for row in csv.DictReader(stream, delimiter="\t"):
            if row[key] in result or not row[lang]:
                raise ValueError(f"Check {row[key]} in {path}")
            result[row[key]] = row[lang]
        return result


def translator(lang, filename="reader-labels.tsv"):
    if lang == "en":
        return lambda text: text
    labels = table(translations / filename, lang)
    words = "|".join(map(re.escape, sorted(labels, key=len, reverse=True)))
    pattern = re.compile(r"(?<!\w)(?:" + words + r")(?!\w)")
    return lambda text: pattern.sub(lambda m: labels[m[0]], text)


afterwords = (("Kit", "Afterword.md"), ("Morgen", "Afterword-Morgen.md"), ("Auke", "Afterword-Auke.md"))
translated_afterwords = {"fr": "Postface", "de": "Nachwort", "es": "Posfacio"}


def afterword_text(path, author, label):
    # Kit and Auke open with a byline. Morgen signs at the end.
    heading = f"# {label}"
    text = path.read_text()
    if not text.startswith(heading + "\n\n"):
        raise ValueError(f"Check the heading in {path}")
    return (text.replace(f"{heading}\n\n*{author}*\n", heading + "\n", 1)
            .replace(heading, f"{heading} — {author}", 1))


def translated_sections(lang):
    numerals = iter("I II III IV V VI VII VIII".split())

    def manuscript(key):
        source, = (root / "Ur").glob(f"{key}-*.md")
        path = translations / lang / source.name
        draft = path.read_text().strip()
        if source.read_text().count("* * *") != draft.count("* * *"):
            raise ValueError(f"Check scene breaks in {path}")
        if key == "01":
            draft = draft.removeprefix("# Ur\n\n#")
        if key == "04":
            join = table(here / "anchors.tsv", lang, "anchor")["widow"]
            if draft.count(f"\n{join}\n") != 1:
                raise ValueError("Check where the Widow enters Thomas II")
            widow = manuscript("05").split("\n\n", 1)[1]
            draft = draft.replace(f"\n{join}\n", f"\n{join}\n\n* * *\n\n{widow}\n")
        return draft

    texts = [(order[key], manuscript(key)) for key in list(order)[:editions[lang][1]]]
    if lang in translated_afterwords:
        for author, filename in afterwords:
            path = translations / lang / filename
            texts.append(("afterword-" + author.lower(),
                          afterword_text(path, author, translated_afterwords[lang])))

    sections = []
    for slug, source in texts:
        heading, text = source.split("\n\n", 1)
        title = heading.lstrip("# ")
        if title == "Thomas":
            title += " " + next(numerals)
        body = check_output(["pandoc", "-f", "markdown-smart-fancy_lists", "-t", "html5", "--wrap=none"],
                            input=text, text=True)
        sections.append(html.fromstring(f'<section id="{slug}"><h1>{escape(title)}</h1>{body}</section>'))
    return sections


def locator(section, lang):
    # A short paragraph prefix, optionally qualified by the preceding paragraph.
    anchors = table(here / "anchors.tsv", lang, "anchor")
    paras = section.findall("p")
    text = [p.text_content().strip() for p in paras]

    def locate(key):
        previous, _, prefix = anchors[key].rpartition("|")
        matches = [p for i, p in enumerate(paras) if text[i].startswith(prefix)
                   and (not previous or i > 0 and text[i-1].startswith(previous))]
        if len(matches) != 1 or prefix == "-":
            raise ValueError(f"{lang} {key}: expected one anchor for {prefix!r}, got {len(matches)}")
        return matches[0]
    return locate


def pictures(section, lang, translate):
    locate = locator(section, lang)
    t = section.get("id") == "thomas-iii"
    name = "Thomas" if t else "Ur"
    doc = pdf.open(ed / (name + "-In-Pictures.pdf"))
    plates = table(here / "plates.tsv", lang, "anchor")
    ends = {27, 29, 33, 36, 37, 41}
    figures = [(key, locate(key)) for key in plates if key.startswith(name.lower() + "-")]
    if len(figures) != (22 if t else 18):
        raise ValueError(f"Missing plates in {name}")
    positions = [section.index(node) for _, node in figures]
    if positions != sorted(positions):
        raise ValueError(f"Check plate order in {name}")
    for key, target in figures:
        num = int(key.split("-")[1])
        alt = plates[key]
        page = doc[num - 1]
        bounds = pdf.Rect()
        for draw in page.get_drawings(extended=True):
            if draw["type"] == "clip":
                bounds |= draw["scissor"]
        full = bounds.is_empty
        if full:
            bounds = page.rect
        if not t and num == 37:
            src = uri(translate(read("ur-lit.svg")).encode(), "svg+xml")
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
        target.addprevious(fig)
        if t and num in ends:
            wrap = html.Element("div", {"class": "transcript"})
            last = locate(f"end-{num}")
            if section.index(last) < section.index(target):
                raise ValueError(f"Invalid prose range for {key}")
            fig.addnext(wrap)
            for x in list(section)[section.index(wrap) + 1 : section.index(last) + 1]:
                wrap.append(x)
    doc.close()
    if not t:
        return ""
    start = section.index(locate("workshop"))
    lines = [p.text_content() for p in list(section)[start:]]
    if len(lines) != 7:
        raise ValueError(f"Check the seven workshop paragraphs in {lang}")
    final = table(here / "anchors.tsv", lang, "anchor")["wheel-over"]
    if not lines[5].endswith(" " + final):
        raise ValueError(f"Check when the wheel turns in {lang}")
    words = [f'<p data-l>{escape(line)}</p>' for line in lines]
    before = lines[5].removesuffix(" " + final)
    words[5] = f'<p><span data-l>{escape(before)}</span> <span data-l>{escape(final)}</span></p>'
    del section[start:]
    section.append(html.Element("div", id="engine-placeholder"))
    return translate(read("engine.html")).replace("{{WORDS}}", "\n".join(words))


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


def source_sections():
    with TemporaryDirectory() as tmp:
        builder = run_path(str(ed / "build-trial.py"))
        # The definitive edition has its own order, independent of the six-Thomas trial.
        keys = list(order)
        assert set(keys) | {"05"} == {
            path.name.split("-")[0] for path in (root / "Ur").glob("[0-9]*.md")
        }
        text = dict(zip(keys, builder["trial"](keys), strict=True))
        for author, filename in afterwords:
            text[author] = afterword_text(root / "Ur" / filename, author, "Afterword")
        path = Path(tmp) / "complete.epub"
        builder["make_epub"](path, text)
        with ZipFile(path) as book:
            return [
                html.fromstring(
                    book.read(f"EPUB/text/ch{n:03}.xhtml").decode().split("\n", 1)[1]
                ).find(".//section")
                for n in range(1, len(text) + 1)
            ]


def eyepiece(section, lang, translate):
    paras = section.findall("p")
    locate = locator(section, lang)
    starts = [locate(f"sussex-{i}") for i in range(1, 11)]
    lunch = locate("lunch")
    lunch.set("id", "after-sussex")
    cuts = [paras.index(p) for p in starts + [lunch]]
    if any(a >= b for a, b in zip(cuts, cuts[1:])):
        raise ValueError(f"Check Sussex page boundaries in {lang}")
    scene = read("../Experiments/Windows/Sussex.html")
    raw = scene.split("const pages=", 1)[1].split(";", 1)[0]
    pages = []
    for a, b in zip(cuts, cuts[1:]):
        pages.append("".join(html.tostring(p, encoding="unicode", with_tail=False)
                             for p in paras[a:b]))
    if lang == "en":
        # The standalone experiment and the novel must agree page for page.
        def prose(page):
            return [" ".join(p.text_content().split()) for p in html.fragments_fromstring(page)]
        assert list(map(prose, json.loads(raw))) == list(map(prose, pages))
    else:
        scene = scene.replace(raw, "{{PAGES}}").replace('lang="en"', f'lang="{lang}"')
        scene = translator(lang, "sussex-labels.tsv")(scene)
        scene = scene.replace("{{PAGES}}", json.dumps(pages, ensure_ascii=False))
    starts[0].addprevious(html.fragment_fromstring(translate(
        '<div class="eyepiece js-only"><button class="btn" id="look" type="button">Look through the second eyepiece ↗</button></div>'
    )))
    return re.sub(r'<link rel="stylesheet".*?>', lambda m: "<style>" + font_css() + "</style>",
                  scene, count=1)


def build(lang="en"):
    translate = translator(lang)
    sections = source_sections() if lang == "en" else translated_sections(lang)
    scene = engine = ""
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
        if key == "the-great-exhibition":
            scene = eyepiece(c, lang, translate)
        if key == "thomas-iii":
            engine = pictures(c, lang, translate)
        elif key == "ur":
            pictures(c, lang, translate)
        body = "".join(html.tostring(x, encoding="unicode") for x in c)
        body = body.replace('<div id="engine-placeholder"></div>', engine)
        end = ""
        if n < len(sections):
            following = sections[n]
            end = f'<a class="next" href="#{following.get("id")}"><span class="small">{translate("Next chapter")}</span><span class="t">{following[0].text_content()} →</span></a>'
        chapters.append(
            f"""<section class="chapter" id="{key}" data-label="{label}" data-title="{short}" aria-labelledby="heading-{key}">
<header class="chapter-head"><p class="chapter-label">{label if not label.isdigit() else ""}</p><h2 id="heading-{key}">{short}</h2></header>
<div class="chapter-body">{body}</div><nav class="chapter-end">{end}</nav></section>"""
        )
    cover_art = Image.open(ed / "Ur-cover.jpg")
    cover_art.thumbnail((960, 1536), Image.Resampling.LANCZOS)
    cover = encode(cover_art)
    cover_alt = translate("Ur by Auke, Morgen and Kit. In the beginning, God was alone. And it was not good.")
    values = dict(
        BOOK_TITLE="Ur",
        FIRST_ID=sections[0].get("id"),
        TOC='<ol class="toc-list">' + "".join(toc) + "</ol>",
        COVER=f'<img class="cover-art" src="{cover}" alt="{escape(cover_alt)}">',
        MASKS=read("plates.svg"),
        CSS=font_css() + "\n" + read("reader.css"),
        JS=translate(read("reader.js")) + "\n" + read("engine.js"),
        CHAPTERS="\n".join(chapters),
    )
    template = read("template.html")
    values["CSS"] += read("sussex.css")
    scope = "sussex2" if lang == "en" else lang
    for key in ("position", "read"):
        values["JS"] = values["JS"].replace(f"ur:{key}", f"ur:{scope}:{key}")
    save = read("sussex.js")
    if lang != "en":
        save = save.replace("en-GB", lang).replace("Ur.html", f"Ur-{lang}.html")
        gift = {"nl": "Ur-nl-met-een-lichtje-in-Sussex", "fr": "Ur-fr-avec-une-lumiere-dans-le-Sussex",
                "de": "Ur-de-mit-einem-Licht-in-Sussex", "es": "Ur-es-con-una-luz-en-Sussex"}
        save = save.replace("Ur-with-a-light-in-Sussex", gift[lang])
        template = template.replace('lang="en-GB"', f'lang="{lang}"')
        template = template.replace("<head>", '<head>\n<meta name="robots" content="noindex">')
        values["CSS"] += "\n.cover figcaption {font-size:clamp(.75rem,4.1cqw,1.1rem);letter-spacing:normal}"
        aliases = {"#c" + k: "#" + order[k] for k in list(order)[:len(sections)]}
        save = f"""(() => {{
  const aliases = {json.dumps(aliases)};
  if (aliases[location.hash]) history.replaceState(null, "", aliases[location.hash]);
}})();
""" + save
    values["JS"] = save + "\n" + values["JS"]
    values["SCENE"] = json.dumps(scene, ensure_ascii=False).replace("<", r"\u003c")
    template = template.replace(
        "<script>{{JS}}</script>",
        read("sussex-dialog.html") + "<script>{{JS}}</script>",
    )
    template = template.replace(
        "{{TOC}}",
        '{{TOC}}<button id="find-sussex" class="btn">The second eyepiece · Sussex</button>',
    )
    out = re.sub(r"{{(\w+)}}", lambda m: values[m[1]], translate(template))
    if not scene or out.count('id="stage"') != 1 or out.count('class="transcript"') != 6:
        raise ValueError(f"Missing interactive content in {lang}")
    # Keep images embedded on the web too. A gifted copy must work offline.
    editions[lang][0].write_text(out)
    web = root / "www" / lang
    web.mkdir(parents=True, exist_ok=True)
    (web / "index.html").write_text(out)


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument(
        "--sussex",
        action="store_true",
        help="Also write the former Ur-Sussex.html filename",
    )
    parser.add_argument("language", choices=editions, nargs="?", default="en")
    args = parser.parse_args()
    if args.sussex and args.language != "en":
        parser.error("--sussex only applies to English")
    build(args.language)
    if args.sussex:
        (ed / "Ur-Sussex.html").write_bytes((ed / "Ur.html").read_bytes())
