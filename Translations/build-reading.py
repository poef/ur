"""Make a standalone Dutch prose copy through Thomas VIII for editorial review."""
from html import escape
from pathlib import Path
from subprocess import check_output

here = Path(__file__).resolve().parent
nl = here / "nl"
order = "01 02 03 03a 06 04 08 07 03b 09 10 11 12 13 14 15 16 17".split()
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
for key in order:
    heading, text = manuscript(key).split("\n\n", 1)
    title = heading.removeprefix("# ")
    if title == "Thomas":
        title += " " + next(numerals)
    nav.append(f'<li><a href="#c{key}">{escape(title)}</a></li>')
    body = check_output(["pandoc", "-f", "markdown-smart", "-t", "html5", "--wrap=none"],
                        input=text, text=True)
    sections.append(f'<section id="c{key}"><h2>{escape(title)}</h2>\n{body}'
                    '<a class="back" href="#inhoud">Terug naar de inhoud</a></section>')

font = (here.parent / "reader/book-font.css").read_text()
font = "\n".join(line.rstrip() for line in font.splitlines())
(here / "Ur-nl-leesproef.html").write_text(f"""<!doctype html>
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
body {{margin:auto; padding:2rem 6vw 5rem; max-width:30em;
      font:clamp(1.25rem,1rem + .6vw,1.5rem)/1.48 "EB Garamond",Georgia,serif}}
header, h2 {{text-align:center}}
h1, h2 {{font-weight:normal; line-height:1.15}}
h1 {{font-size:4em; margin:.2em 0 0}}
nav {{max-width:18em; margin:2em auto}}
a {{color:var(--ink); text-underline-offset:.18em}}
li {{padding:.15em 0}}
section {{padding-top:2em; break-before:page}}
p {{margin:0; widows:2; orphans:2}}
p+p {{text-indent:1.25em}}
blockquote {{margin:1em 4% 2em; font-size:.94em}}
hr {{border:none; text-align:center; height:1.5em; margin:1.2em auto}}
hr::after {{content:"*  *  *"; white-space:pre}}
.back {{display:block; text-align:center; margin:3em 0; font-size:.85em}}
@media print {{body {{font-size:12pt;padding:0}} .back {{display:none}}}}
</style>
<header><h1>Ur</h1>Auke, Morgen en Kit<br>
<small>Nederlandse werkversie · Genesis tot en met Thomas VIII</small></header>
<nav id="inhoud" aria-label="Inhoud"><ol>{''.join(nav)}</ol></nav>
<main>{''.join(sections)}</main>
</html>
""")
