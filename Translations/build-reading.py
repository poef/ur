"""Build a standalone review copy, defaulting to Dutch."""
from argparse import ArgumentParser
from base64 import b64encode
import csv
import json
import re
from html import escape
from pathlib import Path
from subprocess import check_output

here = Path(__file__).resolve().parent
parser = ArgumentParser(description=__doc__)
parser.add_argument("language", nargs="?", choices=("nl", "fr"), default="nl")
lang = parser.parse_args().language
drafts = here / lang

# Shared URL fragments for switching editions. Keep cNN for existing review links.
order = {
    "01": "book-one-genesis", "02": "thomas-i", "03": "book-two-exodus",
    "03a": "the-great-exhibition", "06": "book-four-numbers", "04": "thomas-ii",
    "08": "book-five-deuteronomy", "07": "thomas-iii", "03b": "thomas-iv",
    "09": "book-six-joshua", "10": "thomas-v", "11": "thomas-vi",
    "12": "book-seven-judges", "13": "ur", "14": "book-eight-ruth",
    "15": "thomas-vii", "16": "book-nine-samuel", "17": "thomas-viii",
}
if lang == "fr":
    keys = list(order)[:list(order).index("03b") + 1]
    authors = "Auke, Morgen et Kit"
    filename = "Ur-fr.html"
else:
    keys = list(order)
    authors = "Auke, Morgen en Kit"
    filename = "Ur-nl-leesproef.html"

numerals = iter("I II III IV V VI VII VIII".split())


def manuscript(key):
    source, = (here.parent / "Ur").glob(f"{key}-*.md")
    path = drafts / source.name
    draft = path.read_text().strip()
    if source.read_text().count("* * *") != draft.count("* * *"):
        raise ValueError(f"Check scene breaks in {path}")
    if key == "01":
        draft = draft.removeprefix("# Ur\n\n#")
    if key == "04":
        join = "\nJe ne me les accorde pas.\n" if lang == "fr" else "\nIk geef ze me niet.\n"
        if draft.count(join) != 1:
            raise ValueError("Check where the Widow enters Thomas II")
        widow = manuscript("05").split("\n\n", 1)[1]
        draft = draft.replace(join, join + "\n* * *\n\n" + widow + "\n")
    return draft


reader = here.parent / "reader"
with (here / "reader-labels.tsv").open() as stream:
    labels = {row["en"]: row[lang] for row in csv.DictReader(stream, delimiter="\t")}

# Replace only UI copy, before inserting the novel, CSS and artwork.
pattern = re.compile(r"(?<!\w)(?:" + "|".join(map(re.escape, sorted(labels, key=len, reverse=True))) + r")(?!\w)")


def translate(text):
    return pattern.sub(lambda m: labels[m[0]], text)


nav, sections = [], []
for n, key in enumerate(keys, 1):
    slug = order[key]
    heading, text = manuscript(key).split("\n\n", 1)
    title = heading.lstrip("# ")
    if title == "Thomas":
        title += " " + next(numerals)
    label, _, short = title.partition(" — ")
    if not short:
        short, label = title, ""
    nav.append(f'<li><a href="#{slug}" data-target="{slug}"><span class="num">{n:02}</span>'
               f'<span class="t">{escape(title)}</span></a></li>')
    body = check_output(["pandoc", "-f", "markdown-smart", "-t", "html5", "--wrap=none"],
                        input=text, text=True)
    sections.append((slug, escape(label), escape(short), body))

chapters = []
for i, (slug, label, title, body) in enumerate(sections):
    end = ""
    if i + 1 < len(sections):
        nxt, _, name, _ = sections[i + 1]
        end = (f'<a class="next" href="#{nxt}"><span class="small">{labels["Next chapter"]}</span>'
               f'<span class="t">{name} →</span></a>')
    chapters.append(f'''<section class="chapter" id="{slug}" data-title="{title}" data-label="{label}" aria-labelledby="heading-{slug}">
<header class="chapter-head"><p class="chapter-label">{label}</p><h2 id="heading-{slug}">{title}</h2></header>
<div class="chapter-body">{body}</div><nav class="chapter-end">{end}</nav></section>''')

template = (reader / "template.html").read_text().replace('lang="en-GB"', f'lang="{lang}"')
template = template.replace("<head>", '<head>\n<meta name="robots" content="noindex">')
# The prose drafts have no picture sequences yet.
template = re.sub(r'    <div class="row switch-row">\s*<label for="transcript">.*?</div>\n', '', template, flags=re.S)
js = (reader / "reader.js").read_text()
for key in ("position", "read"):
    js = js.replace(f"ur:{key}", f"ur:{lang}:{key}")
aliases = {"#c" + key: "#" + order[key] for key in keys}
js = f"""(() => {{
  const aliases = {json.dumps(aliases)};
  if (aliases[location.hash]) history.replaceState(null, "", aliases[location.hash]);
}})();
""" + js
cover = b64encode((here.parent / "www/art/b2c622cbd0eeb057.webp").read_bytes()).decode()
download = '''(() => {
  const button = document.querySelector("#download-book");
  button.hidden = false;
  const source = "<!doctype html>\\n<html lang=\\"" + document.documentElement.lang + "\\">" + document.documentElement.innerHTML + "</html>";
  button.onclick = () => {
    const link = document.createElement("a");
    link.href = URL.createObjectURL(new Blob([source], {type:"text/html;charset=utf-8"}));
    link.download = "Ur-" + document.documentElement.lang + ".html";
    link.click();
    setTimeout(() => URL.revokeObjectURL(link.href), 30000);
  };
})();
'''
values = dict(BOOK_TITLE="Ur", FIRST_ID=sections[0][0], MASKS="",
              CSS=(reader / "book-font.css").read_text() + "\n" + (reader / "reader.css").read_text()
              + "\n.cover figcaption {font-size:clamp(.75rem,4.1cqw,1.1rem);letter-spacing:normal}",
              COVER=f'<img class="cover-art" src="data:image/webp;base64,{cover}" alt="Ur · {authors}">',
              TOC='<ol class="toc-list">' + "".join(nav) + "</ol>",
              CHAPTERS="\n".join(chapters), JS=download + translate(js))
book = re.sub(r"{{(\w+)}}", lambda m: values[m[1]], translate(template))
(here / filename).write_text(book)
web = here.parent / "www" / lang
web.mkdir(parents=True, exist_ok=True)
(web / "index.html").write_text(book)
