"""Combine the illustrated editions and any completed Latin chapters. Requires lxml and Pandoc."""
from pathlib import Path
from subprocess import check_output
from argparse import ArgumentParser
from base64 import b64encode
from lxml import html
import json

here = Path(__file__).resolve().parent
reader = here.parent
root = reader.parent
tr = root / 'Translations'
slugs = ['01','02','03','03a','06','04','08','07','03b','09','10','11','12','13','14','15','16','17']
langs = ['en','nl','de','fr','es']

def markdown(md):
    return html.fragment_fromstring(check_output(
        ['pandoc','-f','markdown-smart-fancy_lists','-t','html5','--wrap=none'],
        input=md, text=True),create_parent='div')

def dutch_afterwords():
    for name in ['Kit','Morgen','Auke']:
        f = 'Afterword' + ('' if name == 'Kit' else '-'+name) + '.md'
        title,body = (tr/'nl'/f).read_text().strip().split('\n\n',1)
        assert title == '# Nawoord'
        yield 'afterword-'+name.lower(),['Nawoord',name],markdown(body.removeprefix('*'+name+'*\n\n'))

def rendered(doc,lang):
    for c in doc.xpath('//section[@class="chapter"]'):
        yield c.get('id'),[c.get('data-label'),c.get('data-title')],c.find('div')
    if lang == 'nl' and not doc.xpath('//*[@id="afterword-kit"]'):
        yield from dutch_afterwords()

def latin(chapters):
    for i,slug in enumerate(chapters):
        if i >= len(slugs):break
        names = list((tr/'la').glob(slugs[i]+'-*.md'))
        if not names:continue
        source = names[0].read_text().strip().removeprefix('# Ur\n\n')
        title,body = source.split('\n\n',1)
        name = title.lstrip('# ')
        label,_,short = name.rpartition(' — ')
        if short=='Thomas':short=chapters[slug]['titles']['en'][1]
        yield slug,[label,short],markdown(body)

def markup(item):
    return html.tostring(item,encoding='unicode',with_tail=False)

def add(chapters,lang,source,assets):
    for slug,heading,section in source:
        chapter = chapters.setdefault(slug,dict(titles={},rows=[]))
        chapter['titles'][lang]=heading
        rows=chapter['rows']
        # The six optional transcripts are prose in this edition.
        for wrap in section.xpath('.//div[@class="transcript"]'):wrap.drop_tag()
        # A standalone initial in Alice's letter becomes an empty list in the English EPUB.
        for ol in section.xpath('.//blockquote/ol[@type="A"]'):
            assert not ol.text_content().strip()
            ol.getparent().replace(ol,html.fromstring('<p>A.</p>'))
        for i,node in enumerate(section):
            tag=node.tag
            extra={}
            if tag=='figure':
                plate=node.get('data-plate')
                key=slug+'-'+plate
                img=node.find('img')
                url=img.get('src')
                if key in assets and assets[key]!=url:key+='-'+lang
                if assets.setdefault(key,url)!=url:raise ValueError(key)
                extra=dict(plate=plate,full='full' in node.get('class'),height=img.get('height'))
                value=[key,img.get('alt')]
            elif node.get('id')=='stage':
                tag='stage'
                value=node.xpath('.//*[@data-l]/text()')
                assert len(value)==8
            elif 'eyepiece' in node.get('class',''):
                tag='look'
                value=node.text_content().strip()
            else:
                assert tag in ['p','hr','blockquote'],tag
                value='' if tag=='hr' else markup(node)
                if node.get('id')=='after-sussex':
                    extra['anchor']='after-sussex'
                    value=value.replace(' id="after-sussex"','')
            if lang=='en':
                rows.append(dict(kind=tag,attr=extra,versions={}))
            r=rows[i]
            if (tag,extra)!=(r['kind'],r['attr']):
                raise ValueError((slug,lang,i,tag,extra,r['kind'],r['attr']))
            r['versions'][lang]=value
        if len(section)!=len(rows): raise ValueError((slug,lang,len(section),len(rows)))

def serialize(data):
    return json.dumps(data,ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c')

def build(target,latin_only=False):
    chapters,assets,scenes={},{},{}
    for lang in langs:
        doc=html.parse(str(root/'www'/lang/'index.html'))
        scenes[lang]=json.loads(doc.find('.//script[@id="hillside"]').text)
        if lang=='en':cover=doc.find('.//img[@class="cover-art"]').get('src')
        add(chapters,lang,rendered(doc,lang),assets)
    assert len(chapters)==21
    assert all(list(ch['titles'])==langs for ch in chapters.values())
    add(chapters,'la',latin(chapters),assets)
    if latin_only:
        chapters={slug:c for slug,c in chapters.items() if 'la' in c['titles']}
        assets,scenes={},{}
    assets['cover']=cover
    for name in ['VR','dies-solis','Thomas-I']:
        assets[name]='data:image/png;base64,'+b64encode((tr/'la'/(name+'.png')).read_bytes()).decode()
    print('Latin:', [k for k,v in chapters.items() if 'la' in v['titles']])
    print('Chapters and afterwords:',len(chapters),'Blocks:',sum(len(c['rows']) for c in chapters.values()))
    css=(reader/'reader.css').read_text()
    css=css[css.index('.plate {margin:'):css.index('#thomas-iii [data-plate="3"]')].rstrip()+ '\n#thomas-iii [data-plate="3"] img {clip-path:url(#three-suns)}'
    engine=(reader/'engine.html').read_text().replace('{{WORDS}}','')
    scene=(reader/'sussex-dialog.html').read_text().replace('{{SCENE}}',serialize(scenes))
    tokens={'edition':'latin' if latin_only else 'parallel','font':(reader/'book-font.css').read_text(),'plates':(reader/'plates.svg').read_text(),
            'styles':css+'\n'+(reader/'sussex.css').read_text()+'\n'+(here/'parallel.css').read_text(),
            'chapters':serialize(chapters),'assets':serialize(assets),'dialog':scene,'stage':engine,
            'code':(here/'parallel.js').read_text(),'wheel':(reader/'engine.js').read_text()}
    page=(here/'template.html').read_text()
    for key,value in tokens.items():
        marker='@@'+key+'@@'
        assert page.count(marker)==1,marker
        page=page.replace(marker,value)
    target.parent.mkdir(exist_ok=True,parents=True)
    target.write_text(page,encoding='utf-8')

if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('out',type=Path,nargs='?',default=None)
    parser.add_argument('--latin',action='store_true',help='Only chapters available in Latin')
    args=parser.parse_args()
    build(args.out or root/('www/la/index.html' if args.latin else 'www/parallel/index.html'),args.latin)
