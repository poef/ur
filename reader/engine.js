
{
document.documentElement.classList.add('js');
const $=s=>document.querySelector(s), stage=$('#machine'), finger=$('#finger');
const lines=[...document.querySelectorAll('[data-l]')];
const calm=matchMedia('(prefers-reduced-motion:reduce)').matches;

/* ---------- the engine ---------- */
const X=520,Y=231,PIN=44,ROD=190;                    // wheel centre, crank radius, connecting rod
const wheel=$('#wheel'),rod=$('#rod'),piston=$('#piston');
const pose=th=>{                                     // th: degrees clockwise, with the dent at twelve o'clock at 0
 const a=th*Math.PI/180,px=X-PIN*Math.cos(a),py=Y-PIN*Math.sin(a),jx=px-Math.sqrt(ROD**2-(py-Y)**2);
 wheel.setAttribute('transform',`translate(${X} ${Y}) rotate(${th.toFixed(2)})`);
 $('#rimEdge').setAttribute('transform',wheel.getAttribute('transform'));
 rod.setAttribute('transform',`translate(${jx.toFixed(2)} ${Y}) rotate(${(Math.atan2(py-Y,px-jx)*180/Math.PI).toFixed(3)})`);
 piston.setAttribute('transform',`translate(${jx.toFixed(2)} ${Y})`);
};

/* ---------- the reader's hand ---------- */
let down=false,last=-1e9,seen=false;
const now=()=>performance.now();
// The shadow belongs to the reader's hand, outside the clipped book columns.
const point=(x,y)=>{
 const angle=Math.max(-16, Math.min(16,(x/innerWidth-.5)*24-5));
 finger.style.transform=`translate(${x}px,${y-34}px) rotate(${angle}deg)`;
 last=now();
};
const touch=e=>{const t=e.touches[0];if(t){down=true;point(t.clientX,t.clientY)}};
stage.addEventListener('touchstart',touch,{passive:true});
stage.addEventListener('touchmove',touch,{passive:true});
for(const n of['touchend','touchcancel'])addEventListener(n,e=>{if(!e.touches.length&&down){down=false;last=now()}},{passive:true});
stage.addEventListener('pointermove',e=>{if(e.pointerType!=='touch')point(e.clientX,e.clientY)});
stage.addEventListener('pointerdown',e=>{if(e.pointerType!=='touch'){down=true;point(e.clientX,e.clientY)}});
addEventListener('pointerup',e=>{if(e.pointerType!=='touch'&&down){down=false;last=now()}});
addEventListener('blur',()=>{down=false});
stage.addEventListener('contextmenu',e=>e.preventDefault());

/* ---------- the wheel ---------- */
const REST=-27,TOP=-1.5,LONG=8.5;                    // degrees, degrees, seconds of hanging
let phase,t,th,v,hang,shown;
const show=n=>{if(n>shown){for(let i=shown+1;i<=n;i++)lines[i].classList.add('on');shown=n}};
const go=p=>{phase=p;t=0};
const reset=()=>{go('arrive');th=calm?REST:REST-300;v=0;hang=0;shown=-1;for(const l of lines)l.classList.remove('on');finger.style.opacity=0;pose(th)};
const spring=(to,k,d,dt)=>{v+=((to-th)*k-v*d)*dt;th+=v*dt};
const step=dt=>{
 t+=dt;
 const hand=down||now()-last<650;
 const felt=hand&&phase!=='arrive'&&phase!=='over';
 finger.style.opacity=felt?.86:0;
 if(phase==='arrive'){                               // running down, and stopping short of the flat
  const p=Math.min(1,t/(calm?.6:4.2));
  if(!calm)th=REST-300*(1-p)**2.4;
  if(p===1){v=0;go('stuck');show(0)}
 }else if(phase==='stuck'){                          // it tries, and can't
  spring(REST+(calm?0:5*Math.sin(t*1.5)),18,3.4,dt);
  if(t>.9&&(hand||t>8))go('finger');
 }else if(phase==='finger'){
  show(1);if(t>1.3)show(2);if(t>2.7)show(3);
  spring(hand?REST-9:REST,14,4.5,dt);
  if(t>5&&!hand){go('hang');hang=0;show(4)}
 }else if(phase==='hang'){                           // only while nobody helps
  hang=hand?Math.max(0,hang-dt*4):hang+dt;
  const p=Math.min(1,hang/LONG),climb=1-(1-Math.min(1,p*1.7))**3;
  const shake=calm?0:Math.sin(t*2.1)*1.1*(1-p*.6)+Math.sin(t*5.3)*.35;
  spring(hand?REST-9:REST+(TOP-REST)*climb+shake,hand?14:9,4,dt);
  if(hang>1.6)show(5);
  if(hang>LONG){go('over');v=2;show(6)}
 }else{                                              // round it goes; the flat still catches a little
  const a=((th%360)+540)%360-180,want=(calm?40:128)*(1-.45*Math.exp(-((a/24)**2)));
  v+=(want-v)*Math.min(1,dt*(t<1.2?1.1:2.4));th+=v*dt;
  if(t>2.6)show(7);
 }
 pose(th);
};
let prev=0,raf=0;
const loop=n=>{const dt=Math.min(.04,(n-prev)/1000||0);prev=n;step(dt);raf=seen?requestAnimationFrame(loop):0};
reset();
// Only time the words when the reader can actually see the wheel.
// At large type sizes the prose continues in subsequent columns.
const passage = $('#stage');
const io=new IntersectionObserver(([entry])=>{
 if(entry.intersectionRatio>=.48 && !seen){
   seen=true;prev=now();
   passage.classList.add('playing');
   if(!raf)raf=requestAnimationFrame(loop);
 }else if(!entry.isIntersecting){
   seen=false;down=false;cancelAnimationFrame(raf);raf=0;
   passage.classList.remove('playing');
   reset();
 }
},{threshold:[0,.48,1]});
io.observe(stage);
}
