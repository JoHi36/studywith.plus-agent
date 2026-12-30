// Dieselbe Aufnahme für die Ortswahl und die Prüfung gerichteter Signalwege.
// Die aufgesetzten Linien sind ein Schema. Bewegung ist keine Zeitmessung.
const mitWegen=cfg.linien.length>0;
const kanten=cfg.linien.map(([a,b],i)=>[a,b,i+1]);
const zeichen=i=>i?(mitWegen?'ABCDEF'[i-1]:String(i)):'Wählen';
let foto,geladen=false,bildwahl=null,punkt=0,aktiv=[],zeit=0;
function fotoFeld(){
 const k=min(W/cfg.g[0],(H-53*px)/cfg.g[1]),w=k*cfg.g[0],h=k*cfg.g[1];
 const x=(W-w)*.5,y=(H-48*px-h)*.5;
 return {x,y,w,h,zu:([u,v])=>[x+u*k,y+v*k]}
}
function griff(x,y){
 const m=fotoFeld();let nah=23*px,nummer=0;
 cfg.griffe.forEach((g,i)=>{const [u,v]=m.zu(g),d=hypot(u-x,v-y);if(d<nah){nah=d;nummer=i+1}});
 if(nummer||!mitWegen)return nummer;
 // Ein Tipp zwischen zwei eng benachbarten Verbindungen entscheidet nichts.
 const abstand=([u,v])=>hypot(u-x,v-y)/px;
 if(cfg.orte.some(p=>abstand(m.zu(p))<13))return 0;
 const werte=cfg.linien.map(([a,b,c],j)=>{
  const P=bahn(m,a,b,c);
  let d=99;
  for(let i=3;i<30;i++)d=min(d,abstand(P(i/32)));
  return {d,j}
 }).sort((a,b)=>a.d-b.d);
 return werte[0].d<=14&&werte[1].d-werte[0].d>3?werte[0].j+1:0
}
function bahn(m,a,b,c){
 const A=m.zu(cfg.orte[a]),B=m.zu(cfg.orte[b]),M=m.zu(c);
 return u=>A.map((v,k)=>(1-u)*(1-u)*v+2*(1-u)*u*M[k]+u*u*B[k])
}
function init(){
 foto=new Image();
 foto.onload=()=>{
  if(foto.naturalWidth!==cfg.g[0]||foto.naturalHeight!==cfg.g[1])throw Error('Aufnahme und Koordinaten stimmen nicht überein.');
  geladen=true;invalidate()
 };
 foto.onerror=()=>{throw Error('Die Aufnahme fehlt.')};
 foto.src=plus.asset('befund');
 knob('x',{format:zeichen});
 interact((x,y)=>geladen&&griff(x,y)?{z:val('x')}:false,
  (x,y)=>{const j=griff(x,y);if(j&&val('x')!==j)entered('x',j)},
  p=>{if(p.abbruch)entered('x',p.k.z)},true)
}
function sync(){
 bildwahl=antwortbild(plus,bildwahl);punkt=bildwahl.daten[0];zeit=0;
 aktiv=mitWegen?durchgang(cfg.orte.length,kanten,[0],punkt):[];
 const ziel=plus.open&&!bildwahl.weiter;
 const aktuell=mitWegen?
  'Sperre '+(punkt?zeichen(punkt):'aus')+'. '+cfg.linien.map(([a,b],i)=>zeichen(i+1)+' von '+(a?cfg.namen[a-1]:'Eingang')+' nach '+cfg.namen[b-1]).join('. ')+'. '+
  cfg.namen.map((n,i)=>n+(aktiv[i+1]?' erreichbar':' ohne Signal')).join('. '):
  cfg.hinweise.map((s,i)=>'Punkt '+(i+1)+'. '+s).join(' ')+(punkt?' Gewählt '+punkt+'.':'');
 el.setAttribute('aria-label',(bildwahl.weiter?'Dein Versuch. ':ziel?'Lösung. ':'')+cfg.bildalt+' '+aktuell+(ziel?' '+cfg.kurz:''))
}
function spur(m,j,t){
 const [a,b,c]=cfg.linien[j],P=bahn(m,a,b,c),an=aktiv[a],halt=punkt===j+1;
 const farbe=mix(turq,white,.42);
 for(let i=0;i<2;i++){
  const ok=an&&(!i||!halt),v=Array.from({length:19},(_,k)=>P((i+k/18)/2));
  curve(v,alpha(black,.82),5.5*px);
  curve(v,ok?farbe:alpha(white,.79),2.6*px,null,ok?[]:[4*px,5*px]);
  if(ok){
   const u=(t*.69+j*.31+.17)%1;
   if((u>=.5?1:0)===i){
    const p=P(u);glow(...p,9*px,white,.85);dot(...p,3.8*px,white)
   }
  }
 }
 const u=P(.75),v=P(.78),o=atan2(v[1]-u[1],v[0]-u[0]),end=an&&!halt?farbe:white;
 const a1=k=>[v[0]-8*px*cos(o+k),v[1]-8*px*sin(o+k)];
 curve([a1(-.54),v,a1(.54)],black,5.1*px);
 curve([a1(-.54),v,a1(.54)],end,2.4*px)
}
function paint(t,dt){
 if(!geladen)return false;
 const fest=plus.open&&!bildwahl.weiter;
 if(!fest)zeit+=dt;
 const m=fotoFeld(),f=fest?mix(good,white,.39):mix(gold,white,.10);
 ctx.drawImage(foto,m.x,m.y,m.w,m.h);
 if(mitWegen){
  cfg.linien.forEach((_,j)=>spur(m,j,fest||calm?.22:zeit));
  cfg.namen.forEach((name,j)=>{
   const p=m.zu(cfg.orte[j+1]),c=aktiv[j+1]?mix(turq,white,.47):white;
   const r=(name.length>3?19:13)*px;
   ring(...p,r,c,1.3*px,alpha(black,.90),11*px);
   caption(name,...p,c,14,'center',700,2*r-2*px)
  })
 }
 cfg.griffe.forEach((a,i)=>{
  const p=m.zu(a),an=punkt===i+1;
  if(an)ring(...p,15*px,black,4*px);
  if(an)ring(...p,15*px,f,2.2*px);
  ring(...p,11.3*px,an?black:white,1.4*px,an?f:alpha(black,.91));
  caption(zeichen(i+1),p[0],p[1]+.5*px,an?black:white,15,'center',730,16*px)
 });
 const status=mitWegen?cfg.namen.map((z,j)=>z+(aktiv[j+1]?' an':' aus')).join('   ·   '):cfg.motiv;
 caption(status,W/2,H-33*px,ink,15,'center',610,W-3*px);
 const auf=plus.open?(fest?'Lösung · '+cfg.kurz:'Dein Versuch'):(mitWegen?'Weg antippen zum Sperren':'Punkt antippen oder Regler nutzen');
 caption(auf,W/2,H-11*px,fest?mix(good,ink,light?.57:.17):quiet,14,'center',fest?670:540,W-3*px);
 return mitWegen&&!fest
}
