from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
from pathlib import Path
from math import ceil
import os,random,math
from functools import lru_cache
measure=lru_cache(None)(fm.stringWidth)
os.chdir(Path(__file__).parent)
for face in ('Regular','Italic'):
 fm.registerFont(TTFont(face,'/usr/share/fonts/truetype/liberation/LiberationSerif-'+face+'.ttf'))
C=Canvas('Thomas-in-pictures.pdf',pagesize=(432,648),pageCompression=1)
C.setTitle('Thomas  ·  VII')
C.setAuthor('What We Are')
S=['']+Path('../../Ur/07-Thomas.md').read_text().splitlines()
ink='#1c1917'
red='#bc361e'
paper='#fffcf6'
def color(x):C.setFillColor(x)
def begin():
 color(paper);C.rect(0,0,432,648,fill=1,stroke=0);color(ink)
def end(number=True):
 if number and C.getPageNumber()!=1:
  C.setFont('Regular',9);C.drawCentredString(216,24,str(C.getPageNumber()))
 C.showPage()
def full(file):
 begin();C.drawImage(file,0,0,432,648);end(False)
def picture(name,w,y):
 f,t,b=art[name]
 scale=w/(610 if name=='cliff' else 1024)
 h=scale*(b-t)
 C.saveState();p=C.beginPath();p.rect((432-w)/2,y-h,w,h);C.clipPath(p,stroke=0)
 C.drawImage(f,(432-w)/2-(116*scale if name=='cliff' else 0),y-(1536-t)*scale,1024*scale,1536*scale)
 C.restoreState()
 return y-h
def suns(reverse=False):
 random.seed(82)
 for j in range(3):
  C.saveState();C.translate(45+j*115,495)
  p=C.beginPath();p.rect(0,0,112,104);C.clipPath(p,stroke=0)
  color(ink);C.rect(0,0,112,104,fill=1,stroke=0)
  color(paper)
  for _ in range(92):C.circle(random.random()*112,random.random()*104,random.uniform(.13,.5),fill=1,stroke=0)
  if not reverse:
   C.circle(54,44,32,fill=1,stroke=0)
   if j==2:C.circle(97,64,9,fill=1,stroke=0)
   C.setStrokeColor(paper);C.setLineWidth(1)
   C.bezier(46,74,45,79,51,80,54,79+5*j)
   C.circle(54,80+j*6,2,stroke=0,fill=1)
  else:
   C.setStrokeColor(paper);C.setLineWidth(2)
   C.circle(56,50,33,stroke=1,fill=0)
   for a in range(6):
    v=a*math.pi/3+j*.26
    C.line(56,50,56+33*math.sin(v),50+33*math.cos(v))
   color(red);C.circle(56,50,4,fill=1,stroke=0)
  C.restoreState()
 return 495
def page(a,b,artname=None,width=342):
 pages.append((a,b,artname,width))
def lines(a,b,size=12.4):
 out=[];first=True
 for i in range(a,b+1):
  s=S[i]
  if not s or s=='>' or i==913:continue
  if s=='* * *':
   if not first: out.append(None)
   first=True;continue
  letter=s.startswith('>'); f='Italic' if letter else 'Regular'
  offset=22 if letter else 0
  x=offset+(0 if first or letter else 14)
  first=False
  row=''
  for word in s.removeprefix('> ').split():
   n=(row+' '+word).strip()
   if measure(n,f,size)>338-offset-x:
    out.append((i,x,row,f,True));row='';x=offset
   row=(row+' '+word).strip()
  out.append((i,x,row,f,False))
 if out and out[-1]==None:out.pop()
 return out
def flow(a,b):
 ids=[i for i in range(a,b+1) if S[i] not in ('','>','* * *')]
 from functools import lru_cache
 @lru_cache(None)
 def solve(n):
  if n==len(ids):return 0,[]
  best=1e9,[]
  for k in range(n,len(ids)):
   m=len(lines(ids[n],ids[k]))
   if m>35:break
   c,pg=solve(k+1)
   cost=c+100+(33-m)**2+(0 if S[ids[k]+2:ids[k]+3]==['* * *'] else 6)
   if cost<best[0]:best=cost,[(ids[n],ids[k],None,342)]+pg
  return best
 cost,pg=solve(0)
 assert pg
 pages.extend(pg)
def render(a,b,im,w):
 begin();y=599
 if im=='press':
  color('#0b0908');C.rect(0,0,432,648,fill=1,stroke=0)
  y=picture('wave',432,647)
  y=picture('press',432,y-4)-53
  color(paper)
 elif im=='dust':
  y=picture('dust',432,648)-65
 elif im=='title':
  C.setFont('Regular',30);C.drawCentredString(216,545,'Thomas')
  C.setFont('Italic',11.4);C.drawCentredString(216,496,S[3][2:]);C.drawCentredString(216,478,S[5][2:]);y=435
 elif im in ('sun','wheel'):y=suns(im=='wheel')-22
 elif im:y=picture(im,w,648 if w==432 else 603)-22
 sz=12.4
 while True:
  rows=lines(a,b,sz);lead=min(16.6,(y-46)/len(rows))
  if lead>=sz*1.22 or sz<10:break
  sz-=.2
 print(C.getPageNumber(),a,b,im,len(rows),round(sz,1),round(lead,1),int(y-lead*len(rows)))
 for row in rows:
  y-=lead
  if row is None:continue
  if im in ('press','dust') and row[0] in (825,829,857,865) and row[1]>0:y-=14
  i,x,txt,font,justify=row
  t=C.beginText(47+x,y);t.setFont(font,sz)
  if justify:t.setWordSpace(min(2.4,(338-x-measure(txt,font,sz))/max(1,txt.count(' '))))
  else:t.setWordSpace(0)
  t.textOut(txt);C.drawText(t)
 end(im not in ('press','dust'))
art={}
for file,names in [('strips','picnic mill table stairs'),('sky','leaf jet fingers floor'),('end','cliff wave slit engine'),('more','wine light pair press')]:
 for j,key in enumerate(names.split()):art[key]=('art/'+file+'.png',384*j+4,384*j+380)
for k,t,b in [('cliff',8,415),('wave',418,735),('slit',737,1097),('engine',1099,1530)]:art[k]=('art/end.png',t,b)
art['dust']=('art/ring.png',690,993)
for k,t,b in [('wine',7,387),('light',389,744),('pair',745,1111),('press',1113,1529)]:art[k]=('art/more.png',t,b)
pages=[]
page(7,19,'title')
page(23,33)
page(35,47,'sun')
page(51,65,'cliff',306)
flow(67,219)
page(223,237,'mill')
flow(239,335)
page(339,363,'leaf',334)
flow(365,475)
page(477,493,'jet',414)
flow(497,647)
page(649,657,'wine',396)
page(659,681,'table',432)
pages.append('kettle-04')
page(693,703,'light',432)
pages.append('fall-01')
page(721,741,'fingers',432)
page(743,759,'pair',432)
page(761,779,'floor',432)
pages.append('ride-01')
page(793,817,'wave',432)
page(819,829,'press',432)
pages.extend(['paths','ring'])
page(855,865,'dust',432)
page(869,879,'slit',432)
page(883,915)
pages.append('heel-01')
page(923,939,'stairs',396)
flow(943,993)
page(997,1019)
page(1021,1033,'engine',396)
for item in pages:
 if isinstance(item,str):
  print(C.getPageNumber(),item)
  full('art/'+item+'.png' if '-' not in item else '../Thomas-IV-'+item+'.png')
 else:render(*item)
C.save()
