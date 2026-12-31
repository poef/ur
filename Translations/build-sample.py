"""Build the standalone Dutch reading sample from the pilot manuscript."""
from pathlib import Path
from subprocess import check_output

here = Path(__file__).resolve().parent
root = here.parent
font = (root / "reader/book-font.css").read_text()
body = check_output(["pandoc", "-f", "markdown-smart", "-t", "html5", "--wrap=none",
                     here / "nl/Genesis-proef.md"], text=True)
target = root / "www/nl/sample/index.html"
target.parent.mkdir(parents=True, exist_ok=True)
target.write_text(f"""<!doctype html>
<html lang="nl">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Ur · Genesis · Nederlands leesfragment</title>
<meta name="author" content="Auke, Morgen en Kit">
<meta name="robots" content="noindex">
<style>
{font}
:root {{color-scheme:light dark; background:#fbf8f3; color:#272019; --ink:#784129}}
@media(prefers-color-scheme:dark) {{
  :root {{background:#171513; color:#f0e8da; --ink:#ddb596}}
}}
body {{margin:auto; padding:2.5rem 6vw 5rem; max-width:30em;
      font:clamp(1.3rem,1rem + .65vw,1.55rem)/1.48 "EB Garamond",Georgia,serif}}
header, h1, h2 {{text-align:center; font-weight:normal}}
header, footer {{color:var(--ink); font-size:.84em}}
h1 {{font-size:3.6em; line-height:1; margin:.4em 0 .1em}}
h2 {{font-size:1.15em; margin:0 0 1.8em}}
p {{margin:0}}
p+p {{text-indent:1.3em}}
footer {{margin-top:3em; padding-top:1.4em; border-top:1px solid; text-wrap:pretty}}
footer p+p {{text-indent:0; margin-top:.8em}}
@media print {{body {{font-size:12pt; padding:0}} footer {{break-inside:avoid}}}}
</style>
<header>Leesfragment · Auke, Morgen en Kit</header>
<main>
{body}</main>
<footer>
<p>Hier eindigt het leesfragment. Dank je wel voor het lezen.</p>
<p>Waar bleef je even hangen? Welke zin zou je zelf anders zeggen? En zou je verder willen lezen?</p>
<p>Je kunt je reactie sturen aan degene die je dit fragment heeft gegeven.</p>
</footer>
</html>
""")
