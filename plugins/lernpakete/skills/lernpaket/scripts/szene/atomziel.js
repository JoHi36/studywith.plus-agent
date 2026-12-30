const gruppenA=cfg.orte,stoffA=cfg.stoff;
const aktivA=()=>mix(gold,ink,light?.57:.16),gutA=()=>mix(good,ink,light?.5:.2);
let blickA=[...stoffA.blick],auswahlA=0;
function ortA(){
 return lageM(stoffA,...blickA,W/2,H*.49-4*px,W-34*px,H-103*px)
}
function hitA(ort,x,y){
 const p=ort.punkte,moeglich=[];
 for(const [j,g]of gruppenA.entries()){
  const a=p[g.atom],d=hypot(a.x-x,a.y-y),t=max(a.r+6*px,17*px);
  if(d>t)continue;
  const verdeckt=p.some((b,i)=>g.atom!==i&&b.z+.79*b.r>a.z+.79*a.r+.01&&hypot(b.x-a.x,b.y-a.y)<b.r*.84);
  if(!verdeckt)moeglich.push([d,j+1])
 }
 moeglich.sort((a,b)=>a[0]-b[0]);return moeglich[0]?.[1]||0
}
function nummerA(v){
 return cfg.cH?gruppenA[v-1].merkmal:cfg.element+(cfg.kette?'':' · ')+v
}
function legendeA(i,offen){
 const merk=gruppenA[i-1].merkmal,h=cfg.cH;
 if(!h||(!offen&&h.beim!=='auswahl'))return merk;
 const n=h.anzahl[i-1];
 return merk+'   ·   '+['C ohne H','CH','CH₂','CH₃'][n]
}
function init(){
 knob('x',{format:v=>v?nummerA(v):'Wählen'});
 interact((x,y)=>{
  if(y<20*px||y>H-42*px)return false;
  return {blick:[...blickA],treffer:hitA(ortA(),x,y),dreh:false}
 },(x,y,p)=>{
  const dx=(x-p.x)/px,dy=(y-p.y)/px;if(hypot(dx,dy)>6)p.k.dreh=true;
  if(p.k.dreh)blickA=[p.k.blick[0]+dy*.024,p.k.blick[1]+dx*.021]
 },p=>{
  if(!p.abbruch&&!p.k.dreh&&p.k.treffer)adjust('x',(auswahlA===p.k.treffer?0:p.k.treffer)/gruppenA.length)
 },true)
}
function sync(){
 auswahlA=val('x');
 el.setAttribute('aria-label',cfg.titel+'. '+stoffA.beschreibung+'. '+gruppenA.map((v,i)=>cfg.cH?v.merkmal:'Stelle '+(i+1)+'. '+v.merkmal).join('. ')+'. Auswahl '+(cfg.cH&&auswahlA?legendeA(auswahlA,plus.open):(auswahlA||'offen'))+'.'+(plus.open?' Lösung. '+(cfg.cH?legendeA(result('x').expected,true)+'. ':'')+cfg.kurz:''))
}
function paint(){
 const ort=ortA(),p=ort.punkte,loesung=plus.open?result('x').expected:0;
 const platz=i=>p[gruppenA[i-1].atom];
 const marke=(i,c)=>{
  const a=platz(i),r=a.r+4*px;
  const verdeckt=hitA(ort,a.x,a.y)!==i;
  ctx.setLineDash(verdeckt?[4*px,3*px]:[]);ring(a.x,a.y,r,c,2.1*px);ctx.setLineDash([])
 };
 caption(cfg.titel,W/2,13*px,ink,16,'center',645,W-12*px);
 if(auswahlA){const a=platz(auswahlA);glow(a.x,a.y,a.r+24*px,aktivA(),.56)}
 kugelbildM(stoffA,ort);
 if(auswahlA&&auswahlA!==loesung)marke(auswahlA,aktivA());
 if(loesung)marke(loesung,gutA());
 if(cfg.kette&&loesung)folgeA(ort,loesung);
 const i=loesung||auswahlA,c=loesung?gutA():auswahlA?aktivA():ink;
 caption(i?legendeA(i,!!loesung):cfg.element+' antippen',W/2,H-36*px,c,15,'center',660,W-12*px);
 caption(loesung?cfg.kurz:'Ziehen dreht das Molekül',W/2,H-12*px,loesung?gutA():quiet,14,'center',560,W-10*px);
 return false
}
