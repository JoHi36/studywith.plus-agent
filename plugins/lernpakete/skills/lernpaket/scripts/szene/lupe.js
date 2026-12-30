let eingaben=[];
const waehle=v=>{if(plus.live)plus.set('x',v)};
let antwortFoto=null;
const gruen=()=>mix(good,ink,light?.48:.2),warm=()=>mix(gold,ink,light?.56:.13);
function bioAlt(s){el.setAttribute('aria-label',s+(plus.open?' Lösung. '+cfg.kurz:''))}
function aufloesen(){if(plus.open)caption(cfg.kurz,W/2,H-10*px,gruen(),16,'center',675,W-8*px)}
// Befundsuche auf einem eingebetteten Bild. Markierung, Lupe und Antwort stammen aus denselben Koordinaten.
let original,vergleich,voll=false,kontrolle=false,spurFoto=0,zoomFoto=null;
const fotopunkte=cfg.bildpunkte;
function lupeMass(){
 const [, ,ix,iy]=cfg.feld;
 const frei=H-24*px;
 const tiefe=min(W*.154,frei*.19);
 const neben=min(frei/iy,W*.628/ix);
 const darueber=min((frei-2*tiefe-18*px)/iy,W*.974/ix);
 const stapel=darueber>neben*1.14&&tiefe>=31*px;
 const sx=stapel?darueber:neben;
 const bw=sx*ix,bh=sx*iy;
 const tx=stapel?(W-bw)*.5:W*.018,ty=stapel?3*px:(frei-bh)*.5;
 const rest=W-bw-tx;
 const r=stapel?tiefe:min(rest*.446,frei*.28,(frei-35*px)*.46);
 const cx=stapel?W*.633:tx+bw+rest*.49;
 const cy=stapel?(ty+bh+frei)*.5:max(frei*.477,r+28*px);
 return {tx,ty,bw,bh,cx,cy,r,sx,stapel,orte:fotopunkte.map(([x,y,_,dx,dy])=>[tx+x*sx,ty+y*sx,tx+dx*sx,ty+dy*sx])}
}
function init(){
 eingaben=plus.inputs;
 knob(eingaben[0].id,{format:v=>v?'Punkt '+v:'Wählen'});
 original=new Image();original.onload=()=>{if(original.naturalWidth!==cfg.groesse[0]||original.naturalHeight!==cfg.groesse[1])throw new Error('Das Bild passt nicht zu den Messpunkten.');voll=true;invalidate()};original.onerror=()=>{throw new Error('Das Ausgangsbild fehlt.')};original.src=plus.asset('befund');
 if(cfg.aufloesungsbild){vergleich=new Image();vergleich.onload=()=>{if(vergleich.naturalWidth!==cfg.groesse[0]||vergleich.naturalHeight!==cfg.groesse[1])throw new Error('Lösungsbild hat ein anderes Maß.');kontrolle=true;invalidate()};vergleich.onerror=()=>{throw new Error('Die Markierung fehlt.')};vergleich.src=plus.asset('loesung')}
 interact((x,y)=>{
  if(!voll)return false;const {tx,ty,bw,bh,cx,cy,r}=lupeMass();
  if(x>=tx-2*px&&x<=tx+bw+2*px&&y>=ty-2*px&&y<=ty+bh+2*px)return {direkt:true};
  if(hypot(x-cx,y-cy)<=r){let [u,v]=spurFoto?fotopunkte[spurFoto-1]:cfg.startpunkt;return {direkt:false,u,v}}
  return false
 },(x,y,p)=>{
  const {tx,ty,sx,bw,bh}=lupeMass();
  const x1=p.k.direkt?(x-tx)/sx:p.k.u+(x-p.x)/sx,y1=p.k.direkt?(y-ty)/sx:p.k.v+(y-p.y)/sx;
  const u=clamp(x1,0,bw/sx),v=clamp(y1,0,bh/sx),dist=fotopunkte.map(([a,b,_,dx,dy])=>min(hypot(a-u,b-v),hypot(dx-u,dy-v)));
  zoomFoto=[u,v];const nah=min(...dist);if(nah*sx<=max(18*px,.072*bw))waehle(1+dist.indexOf(nah))
 },()=>{zoomFoto=null},true)
}
function sync(){
 antwortFoto=antwortbild(plus,antwortFoto);
 [spurFoto]=antwortFoto.daten;
 bioAlt((antwortFoto.weiter?'Dein Versuch. ':'')+cfg.bildalt+' '+fotopunkte.map(([x,y,b],i)=>(i+1)+' '+b).join('. ')+'. '+(spurFoto?'Punkt '+spurFoto+' markiert.'+(cfg.kanaele?' Signal '+cfg.kanaele[spurFoto-1]+'.':''):'Noch keine Auswahl.'))
}
// Bei hellen, teildurchsichtigen Skizzen die ursprünglichen Farben deckender anzeigen. Freiräume bleiben durchsichtig.
let deckendbild=null,deckendquelle=null;
function zeigeMotiv(im){
 if(!cfg.deckend)return im;
 if(deckendquelle===im)return deckendbild;
 const [w,h]=cfg.groesse,c=document.createElement('canvas');
 c.width=w;c.height=h;
 const g=c.getContext('2d');
 for(let i=0;i<7;i++)g.drawImage(im,0,0);
 deckendbild=c;deckendquelle=im;
 return c
}
function paint(){
 if(!voll)return false;
 const {tx,ty,bw,bh,cx,cy,r,sx,orte,stapel}=lupeMass();
 const muster=plus.open&&!antwortFoto.weiter;
 const nummer=spurFoto,gew=nummer?nummer-1:-1;
 const [u,v]=!muster&&zoomFoto?zoomFoto:gew>=0?fotopunkte[gew]:cfg.startpunkt;
 const farbe=muster?gruen():warm(),ak=muster?good:gold;
 const im=zeigeMotiv(muster&&kontrolle?vergleich:original);
 const [ax,ay,breit,hoch]=muster?cfg.zielgebiet:cfg.feld;
 ctx.drawImage(im,ax,ay,breit,hoch,tx,ty,bw,bh);
 if(muster&&cfg.reihe){
  for(const [ex,ey,rx,ry] of cfg.reihe){
   ring(tx+ex*sx,ty+ey*sx,rx*sx,alpha(black,.88),3.7*px,null,ry*sx);
   ring(tx+ex*sx,ty+ey*sx,rx*sx,good,1.9*px,null,ry*sx)
  }
 }
 const px0=tx+u*sx,py0=ty+v*sx,faktor=cfg.radius;
 const z=nummer||zoomFoto;
 if(z){
  line(px0,py0,cx,cy,alpha(black,.6),3);
  line(px0,py0,cx,cy,alpha(ak,.8),1.2,[4,3]);
  ring(px0,py0,sx*faktor,alpha(ak,.87),1.2)
 }
 for(let i=0;i<orte.length;i++){
  const [cx1,cy1,x,y]=orte[i];
  const aussage=i===gew,ton=aussage?ak:white;
  const rad=min(12*px,.059*bw);
  line(x,y,cx1,cy1,black,2.7);line(x,y,cx1,cy1,ton,1.3);
  ring(cx1,cy1,3.8,black,2.3);ring(cx1,cy1,3.6,ton,1.45);
  ring(x,y,rad,ton,aussage?2.3:1.55,alpha(black,.87));
  caption(String(i+1),x,y,white,14,'center',700,rad*2)
 }
 ctx.save();ctx.beginPath();ctx.arc(cx,cy,r,0,T);ctx.clip();
 dot(cx,cy,r,black);
 const sk=r/faktor;
 if(cfg.belichtung>1)ctx.filter='brightness('+cfg.belichtung+')';
 ctx.drawImage(im,ax,ay,breit,hoch,cx-u*sk,cy-v*sk,breit*sk,hoch*sk);
 ctx.filter='none';
 if(z){
  ring(cx,cy,r*.277,alpha(black,.56),2);
  ring(cx,cy,r*.277,ak,1.3);
  for(let i=0;i<4;i++){const a=i*T/4;
   line(cx+r*.31*cos(a),cy+r*.31*sin(a),cx+r*.45*cos(a),cy+r*.45*sin(a),ak,1.6)}
 }
 ctx.restore();ring(cx,cy,r,nummer?farbe:quiet,1.75);
 if(stapel)caption(nummer?'Punkt '+nummer:'Lupe',W*.271,cy,nummer?farbe:ink,16,'center',660,W*.334);
 else caption(nummer?'Punkt '+nummer:'Lupe',cx,cy-r-17*px,nummer?farbe:ink,16,'center',660,W-bw-tx-1);
 if(muster)aufloesen();
 else if(plus.open)caption('Dein Versuch',W/2,H-10*px,warm(),16,'center',675,W-8*px);
 else caption(nummer&&cfg.kanaele?'Signal an Punkt '+nummer+' · '+cfg.kanaele[nummer-1]:'Punkt antippen oder im Bild ziehen',W/2,H-10*px,quiet,14,'center',550,W-5);
 return false
}
