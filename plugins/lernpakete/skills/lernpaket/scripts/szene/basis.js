const el=document.getElementById('modell'),ctx=el.getContext('2d'),host=document.getElementById('regler');
const {PI,sin,cos,abs,min,max,sqrt,exp,log,pow,round,floor,atan2,hypot}=Math,T=2*PI;
const calm=matchMedia('(prefers-reduced-motion: reduce)').matches;
const clamp=(v,l=0,h=1)=>max(l,min(h,v)),lerp=(a,b,t)=>a+(b-a)*t,dec=(n,d=0)=>Number(n).toFixed(d).replace('.',',').replace('-','−');
const pigment=v=>'#'+v.map(x=>clamp(round(x),0,255).toString(16).padStart(2,'0')).join(''),mix=(a,b,v)=>pigment([1,3,5].map(i=>lerp(parseInt(a.slice(i,i+2),16),parseInt(b.slice(i,i+2),16),clamp(v))));
const alpha=(c,a)=>c.slice(0,7)+round(clamp(a)*(c.length===9?parseInt(c.slice(7),16):255)).toString(16).padStart(2,'0');
let ink,quiet,accent,petrol,white,black,gold,wine,blue,purple,azure,orange,turq,good,bad,light,font,tones='',bitmaps=new Map;
function colours(){
 const tone=key=>{let v=plus.color(key);return v.startsWith('#')?v:pigment(v.match(/[0-9.]+/g).slice(0,3).map(Number))}, next=tone('text-primary')+tone('accent');
 if(tones===next)return;
 tones=next;bitmaps.clear();
 [ink,quiet,accent,white,black,gold,wine,purple,orange,good,bad]=['text-primary','text-secondary','accent','figure-paper','figure-graphite','figure-gold','figure-wine','purple','orange','green','red'].map(tone);
 light=parseInt(ink.slice(1,3),16)<148;
 font=getComputedStyle(document.body).fontFamily;
 quiet=mix(ink,light?white:black,light?.32:.26);
 blue=mix(accent,white,.28);turq=mix(accent,good,.53);petrol=mix(turq,black,.30);
 azure=mix(turq,white,.44);gold=mix(gold,orange,.15);
}
let W=340,H=350,px=1,scale=1,ww,hh,stamp=0,old=0,secs=0,down=null,drawActive=true;
const val=id=>Number(plus.value(id)),entered=(id,n)=>{if(plus.live)plus.set(id,n)},result=id=>plus.open?plus.result(id):null;
function adjust(id,t){const p=plus.inputs.find(a=>a.id===id);entered(id,+clamp(p.min+round(clamp(t)*(p.max-p.min)/p.step)*p.step,p.min,p.max).toFixed(6))}
const knob=(k,options={})=>{const c=plus.control(k,options);host.append(c);return c};
function line(x,y,x2,y2,c,w=1,dash=[]){ctx.beginPath();ctx.setLineDash(dash);ctx.moveTo(x,y);ctx.lineTo(x2,y2);ctx.strokeStyle=c;ctx.lineWidth=w;ctx.stroke();ctx.setLineDash([])}
function curve(nodes,c,w=1,fill=null,dash=[]){ctx.beginPath();ctx.setLineDash(dash);nodes.forEach(([x,y],i)=>i?ctx.lineTo(x,y):ctx.moveTo(x,y));if(fill){ctx.fillStyle=fill;ctx.fill()}if(c){ctx.strokeStyle=c;ctx.lineWidth=w;ctx.stroke()}ctx.setLineDash([])}
function ring(x,y,r,c,w=1,fill=null,ry=r){ctx.beginPath();ctx.ellipse(x,y,max(.01,r),max(.01,ry),0,0,T);if(fill){ctx.fillStyle=fill;ctx.fill()}if(c){ctx.strokeStyle=c;ctx.lineWidth=w;ctx.stroke()}}
const dot=(x,y,r,c)=>ring(x,y,r,null,0,c);
function linear(x,y,b,d,cs){const a=ctx.createLinearGradient(x,y,b,d);cs.forEach((v,i)=>a.addColorStop(i/(cs.length-1),v));return a}
function glow(x,y,r,c,v=.5){let g=ctx.createRadialGradient(x,y,0,x,y,r);g.addColorStop(0,alpha(c,v));g.addColorStop(.4,alpha(c,v*.34));g.addColorStop(1,alpha(c,0));dot(x,y,r,g)}
function caption(s,x,y,col=ink,size=14,align='center',weight=500,wrap=342){
 ctx.font=weight+' '+min(23/scale,max(size,13*px))+'px '+font;ctx.textBaseline='middle';ctx.textAlign=align;ctx.fillStyle=col;ctx.fillText(s,x,y,wrap);
}
function ball(x,y,r,c,soft=false){
 let key=c+(soft?'s':'b'),im=bitmaps.get(key);
 if(!im){
  im=document.createElement('canvas');im.width=im.height=64;const p=im.getContext('2d');
  p.beginPath();p.arc(32,32,31.8,0,T);
  let g=p.createRadialGradient(19,15,0,33,32,34);
  [[0,mix(c,white,soft?.45:.88)],[.12,mix(c,white,.23)],[.33,c],[.65,mix(c,black,.28)],[.88,mix(c,black,.68)],[1,mix(c,white,.12)]].forEach(([a,b])=>g.addColorStop(a,b));
  p.fillStyle=g;p.fill();bitmaps.set(key,im);
 }
 ctx.drawImage(im,x-r,y-r,2*r,2*r);
}
function seeded(seed){return ()=>((seed=(1664525*seed+1013904223)>>>0)/4294967296)}
function local(e){let b=el.getBoundingClientRect();return [(e.clientX-b.left)/b.width*W,(e.clientY-b.y)/b.height*H]}
function interact(begin,move,end,all=false){
 el.style.touchAction=all?'none':'pan-y';el.style.cursor='grab';
 el.addEventListener('pointerdown',e=>{if(!plus.live||down||e.isPrimary===false)return;let [x,y]=local(e);let k=begin(x,y);if(k===false)return;down={x,y,k,id:e.pointerId};el.setPointerCapture(e.pointerId);el.style.cursor='grabbing';if(move)move(x,y,down);invalidate()});
 el.addEventListener('pointermove',e=>{if(move&&down&&down.id===e.pointerId&&plus.live){move(...local(e),down);invalidate()}});
 for(let z of ['pointerup','lostpointercapture','pointercancel'])el.addEventListener(z,e=>{if(down&&e.pointerId===down.id){const p=down;down=null;p.abbruch=e.type!=='pointerup'||!plus.live;el.style.cursor='grab';if(end)end(p);invalidate()}});
}
let waiting=false;
function resize(){
 let b=el.getBoundingClientRect();if(!(b.width>1&&b.height>1))return;
 let dpr=clamp(devicePixelRatio,1.8,2.7),d=min(b.width/340,b.height/265);
 W=b.width/d;H=b.height/d;px=max(1,1/d);scale=d;
 let nw=round(b.width*dpr),nh=round(b.height*dpr);
 if(nw!==ww||nh!==hh){el.width=ww=nw;el.height=hh=nh;ctx.setTransform(nw/W,0,0,nh/H,0,0)}
}
function tick(time){
 waiting=false;if(!drawActive)return;
 if(!ww)resize();if(!ww)return;
 const dt=calm?0:min(.065,max(0,(time-old)*.001));old=time;secs+=dt;
 ctx.clearRect(0,0,W,H);ctx.save();ctx.lineCap='round';ctx.lineJoin='round';
 let more=paint(secs,dt);ctx.restore();if(!calm&&more!==false)invalidate();
}
function invalidate(){if(!waiting&&drawActive){waiting=true;requestAnimationFrame(tick)}}
