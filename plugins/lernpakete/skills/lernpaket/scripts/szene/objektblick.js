// Treffertest und Farbe verwenden denselben Z-Puffer. Tippen wählt, Ziehen ändert die Ansicht.
let antwortstand=null;
let azimut=0,kippung=0,aktiv=0,zuletzt='',zeichnung=null,kennungen=null,seite=0;
const gradmass=PI/180,interaktiv=cfg.teile.map(x=>x[0]);
const farbeB=()=>mix(azure,ink,light?.58:.1);
function masseB(){
 const s=min(W,H-46*px),x=(W-s)/2,y=(H-s)/2;
 return {s,x,y}
}
function waehleB(x,y){
 if(!kennungen||!plus.live)return;
 const m=masseB(),u=floor((x-m.x)*seite/m.s),v=floor((y-m.y)*seite/m.s);
 if(u<0||u>=seite||v<0||v>=seite)return;
 let k=kennungen[v*seite+u];
 if(!k){
  const r=min(36,round(6*px*seite/m.s)),gefunden=new Set();
  for(let dy=-r;dy<=r;dy++)for(let dx=-r;dx<=r;dx++){
   if(dx*dx+dy*dy>r*r||v+dy<0||v+dy>=seite||u+dx<0||u+dx>=seite)continue;
   const hit=kennungen[(v+dy)*seite+u+dx];if(hit&&interaktiv[hit-1])gefunden.add(hit)
  }
  if(gefunden.size===1)k=[...gefunden][0]
 }
 if(!k||!interaktiv[k-1])return;
 plus.set('x',interaktiv[k-1])
}
function objektname(v){return cfg.namen?cfg.namen[v-1]:cfg.einheit+' '+dec(v)}
function init(){
 knob('x',{format:v=>v?objektname(v):'Wählen'});
 interact((x,y)=>({a:azimut,b:kippung,bewegt:false}),(x,y,p)=>{
  const dx=x-p.x,dy=y-p.y,g=p.k;
  if(!g.bewegt&&hypot(dx,dy)<6*px)return;
  g.bewegt=true;
  azimut=clamp(g.a+dx*162/W,-cfg.weite,cfg.weite);
  kippung=clamp(g.b-dy*85/H,-cfg.hoehe,cfg.hoehe)
 },p=>{if(!p.k.bewegt)waehleB(p.x,p.y)},true)
}
function sync(){
 const vorherOffen=antwortstand?.offen;
 antwortstand=antwortbild(plus,antwortstand);
 aktiv=antwortstand.daten[0];
 if(plus.open&&!vorherOffen){azimut=0;kippung=0}
 const a=cfg.teile.find(x=>x[0]===aktiv);
 el.setAttribute('aria-label',(antwortstand.weiter?'Dein Versuch. ':'')+cfg.alt+(aktiv&&a?' '+objektname(aktiv)+'. '+a[2]:'')+(plus.open?' Lösung. '+cfg.kurz+'. '+cfg.merke:''))
}
function perspektiveB(){
 const az=(cfg.winkel+azimut)*gradmass,tilt=(cfg.neigung+kippung)*gradmass,gain=cfg.zoom*.01;
 const [x,y,z]=cfg.mitte.map(v=>v*.001),a=x*cos(az)+z*sin(az),b=z*cos(az)-x*sin(az);
 return {az,tilt,gain,fasern:cfg.fasern,ausschnitt:cfg.ausschnitt,wahl:interaktiv,shift:[-gain*a,-gain*(y*cos(tilt)-b*sin(tilt))]}
}
function paint(){
 const muster=plus.open&&!antwortstand.weiter;
 const {s,x,y}=masseB(),n=down?342:round(min(818,s*2.7*scale)),key=[n,azimut,kippung,aktiv,tones,muster].join('/');
 if(zuletzt!==key){
  const bone=mix(white,gold,.19),z=muster?good:mix(accent,white,.16),alle=[bone,mix(wine,orange,.54),mix(gold,orange,.27),mix(purple,white,.28),mix(turq,white,.08),z];
  const shader=castShades(alle.map((f,i)=>i===1?[mix(wine,black,.44),mix(wine,orange,.39),mix(orange,white,.43),white]:[mix(i>2?petrol:wine,black,.61),mix(f,black,i===0?(light?.47:.21):.38),i?mix(f,white,.22):bone,white]));
  seite=n;kennungen=new Uint8Array(n*n);
  zeichnung=renderMesh(koerper,n,perspektiveB(),(i,r,a,b,c)=>{
   let [nr,typ]=cfg.teile[i];
   const rgb=shader(aktiv&&nr===aktiv?5:typ,r,a,b,c);
   return aktiv&&nr&&nr!==aktiv?rgb.map(v=>v*.80):rgb
  },kennungen);
  zuletzt=key
 }
 ctx.drawImage(zeichnung,x,y,s,s);
 /* Lagebezug */
 caption(muster?cfg.merke:plus.open?'Dein Versuch':cfg.ansicht,W/2,13*px,ink,15,'center',650,W-5*px);
 if(muster)caption(cfg.kurz,W/2,H-11*px,mix(good,ink,light?.48:.2),15,'center',670,W-7*px);
 else caption(aktiv?objektname(aktiv)+' markiert':'Antippen oder drehen',W/2,H-11*px,aktiv?farbeB():quiet,15);
 return false
}
