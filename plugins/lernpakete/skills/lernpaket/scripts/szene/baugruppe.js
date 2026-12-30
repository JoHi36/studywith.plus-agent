const teileB=cfg.gruppen,stoffB=cfg.stoff;
const ausschnittB=teileB.map(({atome:a})=>({
 atome:a.map(i=>stoffB.atome[i]),
 bindungen:stoffB.bindungen.filter(([i,j])=>a.includes(i)&&a.includes(j)).map(([i,j,o])=>[a.indexOf(i),a.indexOf(j),o])
}));
let auswahlB=0,blickB=[...stoffB.blick];
function szeneB(w,h,p){
 const oben=h*.535;
 const a=lageM(stoffB,...blickB,w/2,(oben+21*p)/2,w-16*p,oben-31*p);
 return {...a,oben}
}
function hitB(x,y){
 const {punkte:p}=szeneB(W,H,px);let n=0,r=22*px;
 for(const [k,g]of teileB.entries())for(const i of g.atome){
  const a=p[i],d=hypot(a.x-x,a.y-y);
  if(d>=r||p.some((b,j)=>j!==i&&b.z+.79*b.r>a.z+.79*a.r+.01&&hypot(b.x-a.x,b.y-a.y)<.9*b.r))continue;
  n=k+1;r=d
 }
 return n
}
function init(){
 knob('x',{format:v=>v?'Teil '+v:'Wählen'});
 interact((x,y)=>{
  if(y<18*px||y>H-25*px)return false;
  return {r:[...blickB],i:hitB(x,y),dreh:false}
 },(x,y,p)=>{
  const dx=x-p.x,dy=y-p.y;
  if(hypot(dx,dy)>6*px)p.k.dreh=true;
  if(p.k.dreh)blickB=[p.k.r[0]+dy/(67*px),p.k.r[1]+dx/(90*px)]
 },p=>{
  if(!p.abbruch&&!p.k.dreh&&p.k.i)adjust('x',(auswahlB===p.k.i?0:p.k.i)/teileB.length)
 },true)
}
function sync(){
 auswahlB=val('x');
 el.setAttribute('aria-label',cfg.titel+'. '+stoffB.beschreibung+'. '+teileB.map((v,i)=>'Teil '+(i+1)+'. '+v.merkmal).join('. ')+'. Auswahl '+(auswahlB||'offen')+'.'+(plus.open?' Lösung. '+cfg.kurz:''))
}
function paint(){
 const a=szeneB(W,H,px),z=plus.open?result('x').expected:0,n=z||auswahlB;
 const farbe=z?mix(good,ink,light?.5:.2):mix(gold,ink,light?.57:.16);
 const x=W/2,hoehe=H-a.oben-31*px;
 caption(cfg.titel,x,12*px,ink,16,'center',645,W-6*px);
 if(n){
  for(const i of teileB[n-1].atome){
   const b=a.punkte[i];
   glow(b.x,b.y,b.r*2.15,farbe,.54);
   dot(b.x,b.y,b.r+1.85*px,farbe)
  }
 }
 kugelbildM(stoffB,a);
 if(n){
  const m=ausschnittB[n-1];
  const b=lageM(m,...blickB,x,a.oben+hoehe*.5,min(W-24*px,266*px),hoehe-4*px);
  kugelbildM(m,b);
  caption(z?cfg.kurz:'Teil '+n+' · Ausschnitt',x,H-12*px,farbe,15,'center',640,W-6*px)
 }else{
  const c=a.oben+hoehe*.44;
  const e=[...new Set(stoffB.atome.map(t=>t[0]))].sort();
  const breit=min(66*px,(W-12*px)/e.length);
  for(const [j,g]of e.entries()){
   const u=x+(j-(e.length-1)*.5)*breit;
   ball(u-10*px,c,7.3*px,atomfarbeM(g));caption(g,u+10*px,c,ink,14,'center',650,22*px)
  }
  caption('Teil antippen · Ziehen dreht',x,H-13*px,quiet,14,'center',580,W-8*px)
 }
 return false
}
