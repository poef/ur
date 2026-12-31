"""Make a standalone Dutch prose copy through Thomas VIII for editorial review."""
from html import escape
from pathlib import Path
from subprocess import check_output

here = Path(__file__).resolve().parent
nl = here / "nl"
# Shared URL fragments for switching editions. Keep cNN for existing review links.
order = {
    "01": "book-one-genesis", "02": "thomas-i", "03": "book-two-exodus",
    "03a": "the-great-exhibition", "06": "book-four-numbers", "04": "thomas-ii",
    "08": "book-five-deuteronomy", "07": "thomas-iii", "03b": "thomas-iv",
    "09": "book-six-joshua", "10": "thomas-v", "11": "thomas-vi",
    "12": "book-seven-judges", "13": "ur", "14": "book-eight-ruth",
    "15": "thomas-vii", "16": "book-nine-samuel", "17": "thomas-viii",
}
numerals = iter("I II III IV V VI VII VIII".split())


def manuscript(key):
    source, = (here.parent / "Ur").glob(f"{key}-*.md")
    path = nl / source.name
    draft = path.read_text().strip()
    if source.read_text().count("* * *") != draft.count("* * *"):
        raise ValueError(f"Check scene breaks in {path}")
    if key == "01":
        draft = draft.removeprefix("# Ur\n\n#")
    if key == "04":
        join = "\nIk geef ze me niet.\n"
        if draft.count(join) != 1:
            raise ValueError("Check where the Widow enters Thomas II")
        widow = manuscript("05").split("\n\n", 1)[1]
        draft = draft.replace(join, join + "\n* * *\n\n" + widow + "\n")
    return draft


nav, sections = [], []
for key, slug in order.items():
    heading, text = manuscript(key).split("\n\n", 1)
    title = heading.removeprefix("# ")
    if title == "Thomas":
        title += " " + next(numerals)
    nav.append(f'<li><a href="#{slug}">{escape(title)}</a></li>')
    body = check_output(["pandoc", "-f", "markdown-smart", "-t", "html5", "--wrap=none"],
                        input=text, text=True)
    sections.append(f'<section id="{slug}"><h2 id="c{key}">{escape(title)}</h2>\n{body}'
                    '<a class="back" href="#inhoud">Terug naar de inhoud</a></section>')

font = (here.parent / "reader/book-font.css").read_text()
font = "\n".join(line.rstrip() for line in font.splitlines())
book = f"""<!doctype html>
<html lang="nl">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex">
<title>Ur · Nederlandse werkversie tot en met Thomas VIII</title>
<style>
{font}
:root {{color-scheme:light dark; background:#fbf8f3; color:#272019; --ink:#784129}}
@media(prefers-color-scheme:dark) {{
  :root {{background:#171513; color:#f0e8da; --ink:#ddb596}}
}}
body {{margin:auto; background:inherit; padding:0 6vw 5rem; max-width:30em;
      font:clamp(1.25rem,1rem + .6vw,1.5rem)/1.48 "EB Garamond",Georgia,serif}}
header, h2 {{text-align:center}}
h1, h2 {{font-weight:normal; line-height:1.15}}
h1 {{font-size:4em; margin:.2em 0 0}}
nav {{max-width:18em; margin:2em auto}}
a {{color:var(--ink); text-underline-offset:.18em}}
li {{padding:.15em 0}}
.tools {{position:sticky; top:0; background:inherit; display:flex; justify-content:space-between;
        font: .9rem/1.5 system-ui,sans-serif; padding:.75rem 0}}
.tools[hidden] {{display:none}}
section, h2, nav {{scroll-margin-top:3rem}}
section {{padding-top:2em; break-before:page}}
p {{margin:0; widows:2; orphans:2}}
p+p {{text-indent:1.25em}}
blockquote {{margin:1em 4% 2em; font-size:.94em}}
hr {{border:none; text-align:center; height:1.5em; margin:1.2em auto}}
hr::after {{content:"*  *  *"; white-space:pre}}
.back {{display:block; text-align:center; margin:3em 0; font-size:.85em}}
@media print {{body {{font-size:12pt;padding:0}} .back, .tools {{display:none}}}}
</style>
<div class="tools" hidden>
<a id="languages" href="../" aria-label="Andere taal kiezen">← Taal</a>
<a href="#inhoud">Inhoud</a>
<a href="./index.html" download="Ur-nl.html">Download</a>
</div>
<header><h1>Ur</h1>Auke, Morgen en Kit<br>
<small>Nederlandse werkversie · Genesis tot en met Thomas VIII</small></header>
<nav id="inhoud" aria-label="Inhoud"><ol>{''.join(nav)}</ol></nav>
<main>{''.join(sections)}</main>
<script>
if (/^https?:$/.test(location.protocol)) {{
  const link = document.getElementById("languages");
  document.querySelector(".tools").hidden = false;
  const chapters = [...document.querySelectorAll("main section")];
  function updateLanguageLink() {{
    const chapter = chapters.findLast(item => item.getBoundingClientRect().top <= innerHeight / 3);
    link.href = chapter ? "../?chapter=" + chapter.id : "../";
  }}
  addEventListener("scroll", updateLanguageLink, {{passive:true}});
  addEventListener("pageshow", updateLanguageLink);
  updateLanguageLink();
}}
</script>
</html>
"""
(here / "Ur-nl-leesproef.html").write_text(book)
web = here.parent / "www/nl"
web.mkdir(parents=True, exist_ok=True)
(web / "index.html").write_text(book)
