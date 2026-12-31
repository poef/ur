"""Build the standalone parallel reading of Genesis. No network or third-party packages."""
from pathlib import Path
from base64 import b64encode
from html import escape
import argparse
import json

here = Path(__file__).resolve().parent
root = here.parents[1]
langs = ('la','en','nl','de','fr','es')

def paragraphs(lang):
    folder = root / 'Ur' if lang == 'en' else root / 'Translations' / lang
    title, chapter, *body = (folder / '01-Genesis.md').read_text(encoding='utf-8').strip().split('\n\n')
    assert title == '# Ur' and chapter.startswith('## '), lang
    assert len(body) == 164 and body[109] == '18462', lang
    return body

def build(target):
    text = {lang: paragraphs(lang) for lang in langs}
    page = (here / 'reader.html').read_text(encoding='utf-8')
    page = page.replace('@FONT@', (root / 'reader/book-font.css').read_text(encoding='utf-8'))
    for src in ('VR.png','dies-solis.png'):
        page = page.replace('@'+src+'@','data:image/png;base64,'+b64encode((here/src).read_bytes()).decode())
    page = page.replace('@INCIPIT@',escape(text['la'][0]))
    page = page.replace('@TEXT@', json.dumps(text, ensure_ascii=False).replace('<',r'\u003c'))
    page = page.replace('@LATIN@','\n'.join('<p>'+escape(t)+'</p>' for t in text['la']))
    target.parent.mkdir(parents=True,exist_ok=True)
    target.write_text(page,encoding='utf-8')

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('out', type=Path, nargs='?', default=root/'www/la/sample/index.html')
    build(parser.parse_args().out)
