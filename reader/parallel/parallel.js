'use strict';
const $=id=>document.getElementById(id);
const readJSON=id=>JSON.parse($(id).textContent);
const chapters=readJSON('data'), art=readJSON('art'), scenes=readJSON('hillside');
const ids=Object.keys(chapters), names={en:'English',nl:'Nederlands',fr:'Français',de:'Deutsch',es:'Español',la:'Latine'};
const available=ids.filter(id=>chapters[id].titles.la);
const book=document.querySelector('article'), narrow=matchMedia('(max-width:800px)');
const stage=$('stage'), toc=$('toc'), sussex=$('sussex'), frame=sussex.querySelector('iframe');
const clean='<!doctype html>\n'+document.documentElement.outerHTML;
const query=new URLSearchParams(location.search);
const edition=document.documentElement.dataset.edition;
const compact=edition==='latin';
const prefix='ur:'+edition+':';
const readSetting=key=>{try{return localStorage.getItem(prefix+key)}catch{return null}};
function saveSetting(key,value){try{localStorage.setItem(prefix+key,value)}catch{}}
let pair=['first','second'].map((key,i)=>{
 const value=query.get(key)??readSetting(key);
 if(i===1 && (value==='off'||value===''))return '';
 return Object.hasOwn(names,value)?value:(compact?['la','en']:['en','nl'])[i];
});
if(pair[0]===pair[1])pair[1]=pair[0]==='en'?'nl':'en';
let current=ids[0], saved=readSetting('place'), size=Number(readSetting('size'))||135;
let rows=[], active=[], timer;
const contents=toc.querySelector('nav');
const firstWords=chapters[ids[0]].rows[0].versions;
const text=(id,lang)=>chapters[id].titles[lang]??chapters[id].titles.en;
const title=(id,lang)=>text(id,lang).filter(Boolean).join(' — ');
function setLink(el,id,caption){
 el.href='#'+id; el.textContent=caption;
}
function visiblePair(){
 const choices=chapters[current].titles;
 const [a,b]=pair;
 if(!choices[a])return [b||'en',''];
 return [a,choices[b]?b:''];
}
function menus(){
 active=visiblePair();
 const roman=pair.includes('la')||compact;
 const image=roman?'VR':'cover';
 if($('jacket').dataset.key!==image){
  $('jacket').dataset.key=image;
  $('jacket').src=art[image];
  $('jacket').alt=roman?'VR · Liber I · Genesis. A Roman fresco of the moon and the ring above a lake.':'Ur by Auke, Morgen and Kit. In the beginning, God was alone. And it was not good.';
  document.querySelector('.authors').textContent=roman?'Auke · Morgen · Kit':'Parallel reading';
 }
 $('first').innerHTML=firstWords[pair[0]];
 $('first').lang=pair[0];
 $('sample').textContent=pair.includes('la')?'Latin draft · '+available.map(id=>text(id,'la')[1]).join(' · '):'';
 $('primary').value=$('left').value=pair[0];
 $('secondary').value=$('right').value=pair[1];
 for(const select of [$('right'),$('secondary')])for(const opt of select.options)opt.disabled=opt.value===pair[0];
 $('swap').disabled=!pair[1];
 $('note').hidden=!pair.includes('la')||!!chapters[current].titles.la;
 $('note').textContent='The Latin draft ends at '+text(available.at(-1),'la')[1]+'. Continuing in '+names[active[0]]+'.';
 contents.replaceChildren();
 ids.forEach(id=>{
  const a=document.createElement('a');
  setLink(a,id,title(id,active[0]));
  if(id===current)a.setAttribute('aria-current','page');
  a.lang=active[0]; contents.append(a);
 });
 if(saved){
  const [chapter]=saved.split('/');
  if(ids.includes(chapter)){
   $('continue').hidden=false;
   setLink($('continue'),saved,'Continue · '+title(chapter,active[0]));
  }
 }
}
function selectPair(i,value){
 if(value===pair[1-i])pair[1-i]=pair[i];
 pair[i]=value;
 saveSetting('first',pair[0]);saveSetting('second',pair[1]);
 preserve(render);
}
for(const [i,select] of [$('primary'),$('secondary'),$('left'),$('right')].entries()){
 for(const [code,label] of Object.entries(names)){
  const opt=new Option(label,code);
  opt.lang=code;select.add(opt);
 }
 if(i%2)select.add(new Option('Off',''));
 select.onchange=()=>selectPair(i%2,select.value);
}
$('swap').onclick=()=>selectPair(0,pair[1]);
$('open').onclick=()=>{toc.showModal();contents.querySelector('[aria-current]').scrollIntoView({block:'center'})};
toc.onclick=e=>{if(e.target.closest('button,a')||e.target===toc)toc.close()};
const timed=Array.from({length:8},()=>{
 const row=document.createElement('div');
 row.className='row';row.dataset.l='';
 $('words').append(row);
 return row;
});
function cells(row,versions,plain=false){
 row.replaceChildren();
 for(const lang of active){
  if(!lang)continue;
  const cell=document.createElement('div');
  cell.lang=lang;
  if(plain){
   const p=document.createElement('p');p.textContent=versions[lang];cell.append(p);
  }else cell.innerHTML=versions[lang];
  row.append(cell);
 }
}
function render(){
 menus();
 const [a,b]=active;
 const c=chapters[current], ix=ids.indexOf(current);
 const [label,name]=text(current,a);
 $('label').textContent=label;
 $('title').textContent=name;
 $('title').parentElement.lang=a;
 $('subtitle').textContent=b&&title(current,b)!==title(current,a)?title(current,b):'';
 $('subtitle').lang=b;
 $('help').textContent=b&&narrow.matches?'Tap a paragraph to reveal the translation.':'';
 setLink($('prev'),ids[ix-1]||'cover','← '+(ix?title(ids[ix-1],a):'Cover'));
 setLink($('next'),ids[ix+1]||'cover',(ids[ix+1]?title(ids[ix+1],a):'Cover')+' →');
 book.id=current;
 book.classList.toggle('solo',!b);
 $('workshop').append(stage);
 book.replaceChildren();
 const fragment=document.createDocumentFragment();
 rows=c.rows.map(({kind,attr,versions},i)=>{
  let row;
  if(kind==='figure'){
   row=document.createElement('figure');
   row.className='plate'+(attr.full?' full':'');row.dataset.plate=attr.plate;
   const img=new Image(1080,Number(attr.height));
   img.loading='lazy';img.decoding='async';img.alt=versions[a][1];img.src=art[versions[a][0]];img.lang=a;
   row.append(img);
  }else if(kind==='stage'){
   row=stage;
   timed.forEach((line,j)=>cells(line,Object.fromEntries(Object.entries(versions).map(([k,v])=>[k,v[j]])),true));
  }else if(kind==='hr')row=document.createElement('hr');
  else if(kind==='look'){
   row=document.createElement('div');row.className='eyepiece';
   const button=document.createElement('button');
   button.id='look';button.className='btn';button.lang=a;button.textContent=versions[a];button.onclick=openScene;
   row.append(button);
  }else{
   row=document.createElement('div');
   row.className='row';row.id=attr.anchor||'p'+(i+1);
   cells(row,versions);
   if(narrow.matches&&b){
    row.setAttribute('role','button');row.tabIndex=0;
    row.setAttribute('aria-expanded','false');
   }
  }
  fragment.append(row);
  return row;
 });
 book.append(fragment);
 if(active.includes('la')||compact){
  const fresco=new Image(1536,1024);
  fresco.className='roman';fresco.loading='lazy';
  if(current==='book-one-genesis'){
   fresco.src=art['dies-solis'];fresco.alt='A ladder resting against the gutter behind an empty house after rain.';
   book.append(fresco);
  }else if(current==='thomas-i'){
   fresco.src=art['Thomas-I'];fresco.alt='A stone relief. Two men share wine under the vine. The ship lifts free. One of them is at his bench with the engine.';
   const division=book.querySelectorAll('hr')[1];
   division.before(fresco);
  }
 }
 progress();
}
function toggle(row){
 if(row?.hasAttribute('aria-expanded')&&!getSelection().toString()){
  row.setAttribute('aria-expanded',row.getAttribute('aria-expanded')!=='true');
  progress();
 }
}
book.onclick=e=>{if(!e.target.closest('a,button'))toggle(e.target.closest('.row'))};
book.onkeydown=e=>{
 if(e.target.matches('[aria-expanded]')&&['Enter',' '].includes(e.key)){e.preventDefault();toggle(e.target)}
};
function anchor(){
 const y=$('bar').getBoundingClientRect().bottom+15;
 let lo=0,hi=rows.length;
 while(lo<hi){
  const mid=(lo+hi)>>1;
  if(rows[mid].getBoundingClientRect().bottom<=y)lo=mid+1;else hi=mid;
 }
 return Math.min(rows.length-1,lo);
}
function preserve(fn){
 const i=anchor(),y=rows[i].getBoundingClientRect().top;
 const below=book.getBoundingClientRect().top<=$('bar').offsetHeight+16;
 fn();
 if(below)scrollBy(0,rows[i].getBoundingClientRect().top-y);
}
function applySize(){
 size=Math.min(185,Math.max(100,size));
 document.documentElement.style.setProperty('--size',size/100+'rem');
 $('more').disabled=size===185;$('less').disabled=size===100;
}
for(const [id,d] of [['more',10],['less',-10]])$(id).onclick=()=>preserve(()=>{size+=d;applySize();saveSetting('size',size)});
narrow.onchange=()=>preserve(render);
function progress(){
 const y=book.getBoundingClientRect().top;
 const f=Math.max(0,Math.min(1,($('bar').offsetHeight-y)/Math.max(1,book.offsetHeight-innerHeight+90)));
 $('track').style.width=f*100+'%';
 clearTimeout(timer);
 if(scrollY<$('cover').offsetHeight-5)return;
 timer=setTimeout(()=>{
  saved=current+'/'+anchor();saveSetting('place',saved);
  $('continue').hidden=false;setLink($('continue'),saved,'Continue · '+title(current,active[0]));
 },220);
}
function showRow(node){scrollBy(0,node.getBoundingClientRect().top-$('bar').offsetHeight-8)}
function openScene(){
 sussex.showModal();frame.srcdoc=scenes[active[0]]||scenes.en;
}
$('leave-sussex').onclick=()=>sussex.close();
sussex.onclose=()=>{frame.contentWindow.postMessage({leave:true},'*');frame.removeAttribute('srcdoc')};
frame.onload=()=>{if(sussex.open)frame.focus()};
window.sussexBook={
 pulses:readJSON('sussex-light'),
 finish(){sussex.close();showRow($('after-sussex'))},
 save(take){
  const marker='<script id="sussex-light" type="application/json">';
  const start=clean.indexOf(marker)+marker.length;
  const file=new Blob([clean.slice(0,start),JSON.stringify(take),clean.slice(clean.indexOf('<',start))],{type:'text/html'});
  const link=document.createElement('a');
  link.href=URL.createObjectURL(file);link.download='Ur-Parallel-Sussex.html';link.click();
  setTimeout(()=>URL.revokeObjectURL(link.href),30000);
 }
};
history.scrollRestoration='manual';
function go(){
 const [slug,i]=location.hash.slice(1).split('/');
 const dest=slug==='sussex'?'the-great-exhibition':slug==='workshop'?'thomas-iii':slug;
 if(!ids.includes(dest)){
  if(!rows.length)render();
  scrollTo(0,0);return;
 }
 if(current!==dest||!rows.length){current=dest;render()}
 if(slug==='workshop')showRow(stage);
 else if(slug==='sussex'){showRow($('look'));openScene()}
 else if(rows[Number(i)])showRow(rows[Number(i)]);
 else scrollTo(0,$('cover').offsetHeight);
 progress();
}
document.addEventListener('click',e=>{
 const a=e.target.closest('a[href^="#"]');
 if(a&&a.hash===location.hash){e.preventDefault();go()}
});
addEventListener('scroll',progress,{passive:true});
addEventListener('resize',progress);
addEventListener('hashchange',go);
if(compact)document.title='VR · Genesis et Thomas I · Auke, Morgen & Kit';
applySize();go();
document.fonts.ready.then(()=>{if(location.hash && !sussex.open)go()});
