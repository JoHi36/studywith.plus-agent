const gruppenM=[0,1,2],stoffM=cfg.stoffe,anblickM=stoffM.map(s=>s.blick),detailsM=stoffM.map(s=>s.beschreibung);
const gruen=()=>mix(good,ink,light?.48:.2),warm=()=>mix(gold,ink,light?.56:.13);
let eingaben=[];
const zielwert=()=>plus.open?result('x').expected:null,waehle=v=>adjust('x',v/3);
function bioLesen(){return [val('x')]}
function bioAlt(s){el.setAttribute('aria-label',s+(plus.open?' Lösung. '+cfg.kurz:''))}
function aufloesen(){
 if(plus.open)caption(cfg.kurz,W/2,H-10*px,gruen(),16,'center',675,W-8*px)
}
function ziffer(x,y,n,selected,r=11){
 const ziel=plus.open&&zielwert()===n,farbe=ziel?gruen():selected?warm():quiet;
 if(ziel||selected)glow(x,y,r*2.35,farbe,.54);
 ring(x,y,r,farbe,selected||ziel?2.7:1.4,light?white:mix(black,petrol,.22));
 caption(n+'',x,y,ink,14,'center',700,r*1.65)
}
let wertM=0,winkelM=gruppenM.map(k=>[...anblickM[k]]),zeitM=0;
function reihenM(hoch,p,aktiv){
 const h=(hoch-52*p)/3;
 const gewinn=aktiv>0?min(.42*h,max(0,2*(h-44*p))):0;
 let ort=26*p;const lagen=[];
 for(let i=0;i<3;i++){
  const l=h+(i+1===aktiv?gewinn:-gewinn*.5);
  lagen.push([ort,ort+l,ort+l*.5,l]);ort+=l
 }
 return lagen
}
function rasterM(){
 const aktiv=cfg.nahblick?(plus.open?zielwert():wertM):0;
 const lagen=reihenM(H,px,aktiv);
 return {lagen,links:W*.108}
}
function init(){
 eingaben=plus.inputs;
 knob(eingaben[0].id,{format:v=>v?'Modell '+v:'Wählen'});
 interact((x,y)=>{
  const i=rasterM().lagen.findIndex(([a,b])=>y>=a&&y<b);
  if(i<0||i>2||x<.02*W||x>W*.95)return false;
  zeitM=2.4;return {i,a:[...winkelM[i]],dreh:false}
 },(x,y,p)=>{
  const {i,a}=p.k;
  if(hypot(p.x-x,p.y-y)>6*px)p.k.dreh=true;
  if(p.k.dreh)winkelM[i]=[a[0]+(y-p.y)*.029/px+(x-p.x)*.012/px,clamp(a[1]+(x-p.x)*.007/px,-.92,.92)]
 },p=>{if(p.abbruch)winkelM[p.k.i]=p.k.a;else if(!p.k.dreh)waehle(1+p.k.i)},true)
}
function sync(){
 [wertM]=bioLesen();
 bioAlt('Wasserstoff nicht abgebildet. '+gruppenM.map((g,i)=>'Modell '+(i+1)+'. '+detailsM[g]+(cfg.merkmal?' Hervorgehobene C-Atome für '+farbspurM().symbol+': '+stoffM[g].akzent.length+'.':'.')).join(' ')+' Auswahl '+(wertM||'offen')+'.')
}
function farbspurM(){
 if(!cfg.merkmal)return null;
 return cfg.merkmal==='methyl'?{symbol:'CH₃',farbe:gold}:{symbol:'C=C',farbe:turq}
}
function paint(t,dt){
 const {lagen,links}=rasterM();
 zeitM=min(2.4,zeitM+dt);
 const schwenk=calm||down?0:sin(zeitM*T/2.4)*.10;
 const spur=farbspurM();
 const legende=spur?[...cfg.elemente,spur.symbol]:cfg.elemente;
 legende.forEach((a,i)=>{
  const mark=spur&&a===spur.symbol;
  const x=(.5+(i-(legende.length-1)*.5)*.224)*W-(mark?8*px:0);
  ball(x-7*px,10*px,6*px,mark?spur.farbe:atomfarbeM(a));caption(a,x+4*px,10*px,ink,15,'left',610,(mark?38:24)*px)
 });
 gruppenM.forEach((g,i)=>{
  const stoff=stoffM[g],[,,yy,h]=lagen[i],[u,v]=winkelM[i];
  const lage=lageM(stoff,u+schwenk,v,W*.567,yy,W*.737,h*.88);
  if(wertM===i+1||plus.open&&zielwert()===i+1){
   const f=plus.open&&zielwert()===i+1?gruen():warm();
   glow(W*.567,yy,min(W*.31,h*.68),f,.175);
   line(links+17*px,yy,links+31*px,yy,f,1.8*px)
  }
  kugelbildM(stoff,lage,spur?{punkte:stoff.akzent,farbe:spur.farbe,art:cfg.merkmal}:null);ziffer(links,yy,i+1,wertM===i+1,10.5*px)
 });
 if(!plus.open)caption('Ziehen dreht · Antippen wählt',W*.5,H-10*px,quiet,14,'center',550,W-5*px);
 aufloesen();return !calm&&zeitM<2.4
}
