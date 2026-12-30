// Nur eine lokale Aufnahme. Der Spieler erzeugt Regler und Auswertung.
let eingaben=[];
const zielwert=()=>plus.open?result('x').expected:null;
const warm=()=>mix(gold,ink,light?.56:.13);
function aufloesen(){if(plus.open)caption(cfg.kurz,W/2,H-10*px,mix(good,ink,light?.48:.2),16,'center',675,W-8*px)}
function bioAlt(s){el.setAttribute('aria-label',s+(plus.open?' Lösung. '+cfg.kurz:''))}
// Verschiebbarer Messschenkel auf einem maßhaltigen Ausschnitt. Bildkoordinaten in Pixeln der Originaldatei.
let praep,bereit=false,weite,flaeche;
const abbildung=v=>cfg.anker+v*cfg.richtung*cfg.mass[0]/cfg.mass[1];
function init(){
 praep=new Image();
 praep.onload=()=>{
  if(praep.naturalWidth!==cfg.groesse[0]||praep.naturalHeight!==cfg.groesse[1])throw new Error('Andere Pixelmaße als bei der Kalibrierung.');
  bereit=true;invalidate()
 };
 praep.onerror=()=>{throw new Error('Messaufnahme fehlt.')};
 praep.src=plus.asset('aufnahme');
 eingaben=plus.inputs;
 knob('x',{format:v=>dec(v)+' '+cfg.einheit});
 interact((x,y)=>{
  if(!flaeche||!bereit||x<flaeche.l||x>flaeche.r||y<flaeche.ob-8||y>flaeche.un+10)return false;
  const dx=x-flaeche.x;
  return {versatz:abs(dx)<13*px?dx:0}
 },(x,y,p)=>adjust('x',(x-p.k.versatz-flaeche.null)*cfg.richtung/flaeche.unit/eingaben[0].max),null,true)
}
function sync(){
 weite=val('x');
 bioAlt(cfg.beschreibung+' Die durchgezogene Marke ohne Griff bleibt fest. Der bewegliche Messschenkel steht '+dec(weite)+' '+cfg.einheit+(cfg.richtung===1?' rechts':' links')+' davon.')
}
function paint(){
 const d=cfg.richtung,[a,b]=cfg.grenzen;
 const breite=min(W,H*1.72),l=.5*(W-breite),r=l+breite,zoom=breite/(b-a);
 const h=min(H-(plus.open?83:57)*px,2*min(cfg.zeile,cfg.unterkante-cfg.zeile)*zoom),cy=(H-(plus.open?27:0)*px)*.5;
 const ob=cy-h/2,un=cy+h/2;
 const X=u=>l+(u-a)*zoom,x0=X(cfg.anker),x=X(abbildung(weite));
 const schiene=cy-h*.29,mass=cfg.mass[0]*zoom,unit=mass/cfg.mass[1];
 flaeche={l,r,ob,un,x,null:x0,unit};
 const hell=mix(white,gold,.17),tuerkis=mix(turq,white,.28),gelb=mix(gold,white,.15),schwarz=black;
 const strecke=(x1,y1,x2,y2,c,w=2,dash=[])=>{
  line(x1,y1,x2,y2,alpha(schwarz,.84),w+2.6,dash);line(x1,y1,x2,y2,c,w,dash)
 };
 caption(cfg.ansicht,l+2,ob-15*px,ink,16,'left',640,breite*.62);
 caption(dec(weite)+' '+cfg.einheit,r-2,ob-15*px,warm(),18,'right',700,breite*.35);
 if(!bereit)return false;
 ctx.save();ctx.imageSmoothingQuality='high';
 ctx.drawImage(praep,a,cfg.zeile-h/(2*zoom),b-a,h/zoom,l,ob,breite,h);
 const klein=min(x0,x),gross=max(x0,x);
 line(l+3,cy,r-3,cy,alpha(schwarz,.6),2.6,[1,5]);
 line(l+3,cy,r-3,cy,alpha(white,.88),1.1,[1,5]);
 if(cfg.rand!==undefined){
  const u=X(cfg.rand);
  strecke(u,ob+5,u,un-5,white,1.3,[5,6]);
  ctx.fillStyle=alpha(tuerkis,.18);ctx.fillRect(klein,schiene+5,gross-klein,cy-schiene-5)
 }
 if(plus.open){
  const z=X(abbildung(zielwert())),rand=(eingaben[0].tolerance||0)*unit;
  ctx.fillStyle=alpha(good,.20);ctx.fillRect(z-rand,ob,rand*2,h);
  strecke(z,ob+2,z,un-2,mix(good,white,.25),2,[5,5])
 }
 strecke(x0,schiene,x,schiene,hell,2);
 for(let i=1;i*cfg.mass[1]/4<weite;i++){
  const u=x0+d*mass*i/4,dy=i%4?3.2:6.5;
  strecke(u,schiene-dy,u,schiene+dy,hell,1.3)
 }
 for(let [u,c]of [[x0,tuerkis],[x,gelb]]){
  strecke(u,schiene-5,u,cy+24,c,2.4);
  ring(u,cy,6,schwarz,4.5);ring(u,cy,6,c,2);
  if(u===x){
   ring(u,schiene,11,schwarz,2,c);
   for(const at of [-3,0,3])line(u+at,schiene-4,u+at,schiene+4,schwarz,1.2)
  }else{
   ring(u,schiene,4.7,schwarz,1.9,c)
  }
 }
 ctx.restore();
 const sy=un+14*px;
 line(l+3,sy,l+3+mass,sy,ink,2.4);
 for(const u of [l+3,l+3+mass])line(u,sy-4,u,sy+4,ink,1.7);
 caption(cfg.mass[1]===1000&&cfg.einheit==='nm'?'1 µm':dec(cfg.mass[1])+' '+cfg.einheit,l+mass+13,sy,ink,14,'left',600,breite*.23);
 if(cfg.rand!==undefined||!plus.open)caption(cfg.rand!==undefined?cfg.legende:'Griff ziehen',r-3,sy,quiet,14,'right',580,breite*.34);
 aufloesen();return false
}
