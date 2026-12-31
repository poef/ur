"""Build the illustrated trial editions. Requires pymupdf, lxml and weasyprint."""
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
from base64 import b64decode
from hashlib import sha256
from html import escape
import re
import pymupdf as pdf
from lxml import etree as xml
from weasyprint import HTML, CSS

here = Path(__file__).resolve().parent
editions = here.parent / 'Editions'
with ZipFile(here/'Ur-trial.epub') as src:
    files = {key:src.read(key) for key in src.namelist()}
pictures = {7:'Thomas',14:'Ur'}
chapters = {i:xml.fromstring(files[f'EPUB/text/ch{i:03}.xhtml']).find('.//{*}section')
            for i in range(1,16)}
titles = {i:c[0].text for i,c in chapters.items()}
def source(i):
    return pdf.open(editions / (pictures[i]+'-In-Pictures.pdf'))

def make_pdf():
    css=CSS(string="""
    @page {size:432pt 648pt;margin:46pt 47pt 49pt;background:#fffcf6}
    body {margin:0;color:#1c1917;font:12.4pt/16.6pt "Liberation Serif",serif}
    h1 {font:normal 27pt/32pt "Liberation Serif";text-align:center;margin:42pt 0 36pt}
    p {text-align:justify; text-indent:14pt;margin:0;orphans:2;widows:2}
    h1+p,hr+p,blockquote+p,blockquote p {text-indent:0}
    blockquote {margin:0 6pt 24pt;font:italic 11.4pt/16pt "Liberation Serif";break-inside:avoid}
    blockquote p {text-align:center}
    hr {border:none;height:0;margin:20pt 0;break-after:avoid}
    .contents {font-size:13pt;line-height:24pt}
    .contents span {float:right;font-variant-numeric:tabular-nums}
    """)
    def typeset(markup):
        return pdf.open(stream=HTML(string='<html lang="en"><body>'+markup+'</body></html>').write_pdf(stylesheets=[css]), filetype='pdf')
    book=pdf.open()
    book.new_page(width=432,height=648).insert_image(pdf.Rect(0,0,432,648),filename=str(editions/'Ur-cover.jpg'))
    book.new_page(width=432,height=648)
    toc=[]
    rows=[]
    for i,c in chapters.items():
        first=len(book)+1
        toc.append([1,titles[i],first])
        rows.append(f'<div class="contents"><span>{first}</span>{titles[i]}</div>')
        if i in pictures:
            doc=source(i)
            for j,p in enumerate(doc):
                # Replace only the original local folios.
                for w in p.get_text('words'):
                    if w[4]==str(j+1) and w[1]>596 and abs((w[0]+w[2])/2-216)<15:
                        p.add_redact_annot(pdf.Rect(w[:4]),fill=False)
                        p.apply_redactions(images=0,graphics=0)
                        break
                else:
                    continue
                p.insert_textbox((100,615,332,639),str(first+j),fontname='tiro',fontsize=9,align=1)
        else:
            doc=typeset(xml.tostring(c,encoding='unicode',method='html'))
            for j,p in enumerate(doc):
                if j:
                    p.insert_textbox((100,615,332,639),str(first+j),fontname='tiro',fontsize=9,align=1)
        print(i,first,len(doc),flush=True)
        book.insert_pdf(doc)
    contents=typeset('<h1>Contents</h1>'+''.join(rows))
    assert len(contents)==1
    book[1].show_pdf_page(book[1].rect,contents,0)
    for _,title,num in toc:
        rect=book[1].search_for(title)[0]
        book[1].insert_link(
                            {'kind':pdf.LINK_GOTO,'from':pdf.Rect(45,rect.y0,387,rect.y1),'page':num-1,'to':pdf.Point(0,0)})
    book.set_toc(toc)
    book.set_metadata({'title':'Ur · Illustrated trial','author':'Auke, Morgen and Kit'})
    book.save(here/'Ur-illustrated.pdf',garbage=4,deflate=True)

def make_epub():
    opf=xml.fromstring(files['EPUB/content.opf'])
    manifest=opf.find('{*}manifest')
    spine=opf.find('{*}spine')
    meta=opf.find('{*}metadata')
    old_id=meta.find('{*}identifier').text
    meta.find('{*}identifier').text='urn:uuid:9c131507-2c65-476e-bef6-f8c26363aeac'
    files['EPUB/toc.ncx']=files['EPUB/toc.ncx'].replace(old_id.encode(),meta.find('{*}identifier').text.encode())
    meta.find('{*}title').text='Ur · Illustrated trial'
    for m in list(meta):
        if m.get('property')=='schema:accessModeSufficient': meta.remove(m)
    xml.SubElement(meta,'meta',property='schema:accessMode').text='visual'
    def add(key,href,kind,content,**kw):
        xml.SubElement(manifest,'item',id=key,href=href,attrib={'media-type':kind},**kw)
        files['EPUB/'+href]=content
    captions={27:(683,689),29:(705,719),33:(785,791),36:(833,845),37:(847,853),41:(917,921)}
    lines=(here.parent/'Ur/07-Thomas.md').read_text().splitlines()
    for i in pictures:
        prefix=f'ch{i:03}'
        old=spine.find(f'*[@idref="{prefix}_xhtml"]')
        pos=spine.index(old)
        spine.remove(old)
        manifest.remove(manifest.find(f'*[@id="{prefix}_xhtml"]'))
        for j,p in enumerate(source(i),1):
            name=prefix if j==1 else f'{prefix}-{j:02}'
            svg=xml.fromstring(p.get_svg_image().encode())
            svg.set('width','100%')
            svg.set('height','100%')
            for im in svg.iter('{*}image'):
                attr='{http://www.w3.org/1999/xlink}href'
                header,data=im.get(attr).split(',',1)
                raw=b64decode(data)
                key='ill'+sha256(raw).hexdigest()[:16]
                assert header=='data:image/jpeg;base64'
                path='media/'+key+'.jpg'
                if 'EPUB/'+path not in files: add(key,path,'image/jpeg',raw)
                im.set(attr,'../'+path)
            for u in svg.iter('{*}use'): u.attrib.pop('data-text',None)
            text=re.sub(r'\n'+str(j)+r'\s*$','',p.get_text()).strip()
            if i==7 and j in captions:
                a,b=captions[j]
                text=' '.join(lines[a-1:b])
            if not text:
                text='A great curling wave of blue and gold sweeps around a blazing sun.'
            markup=f'''<!DOCTYPE html>
<html xmlns="http://www.w3.org/1999/xhtml" lang="en"><head>
<title>{titles[i]} · {j}</title><meta name="viewport" content="width=864,height=1296"/>
<style>html,body{{padding:0;margin:0;width:100%;height:100%}}svg{{display:block;width:100%;height:100%}}
.transcript{{position:absolute;top:0;left:0;width:1px;height:1px;overflow:hidden;clip:rect(0,0,0,0)}}</style>
</head><body id="{chapters[i].get('id') if j==1 else name}">
<div class="transcript">{escape(' '.join(text.split()))}</div>
{xml.tostring(svg,encoding='unicode')}</body></html>'''
            add(name+'_xhtml','text/'+name+'.xhtml','application/xhtml+xml',markup.encode(),properties='svg')
            spine.insert(pos+j-1,xml.Element('itemref',idref=name+'_xhtml',properties='rendition:layout-pre-paginated rendition:spread-none'))
    files['EPUB/content.opf']=xml.tostring(opf,encoding='utf-8',xml_declaration=True)
    with ZipFile(here/'Ur-illustrated.epub','w') as out:
        for key,data in files.items():
            out.writestr(key,data,compress_type=0 if key=='mimetype' else ZIP_DEFLATED)

if __name__=='__main__':
    make_epub()
    make_pdf()
