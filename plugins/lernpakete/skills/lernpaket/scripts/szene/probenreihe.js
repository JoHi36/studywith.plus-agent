let zustandR=null,fotoR,daR=false;
const warm=()=>mix(gold,ink,light?.57:.13),gruen=()=>mix(good,ink,light?.48:.2);
function rasterR(){
 const [,,w,h]=cfg.feld,z=min(.988*W/w,(H-92*px)/h);
 const breite=z*w,hoehe=z*h,left=(W-breite)*.5,top=(H-92*px-hoehe)*.5+3*px;
 return {breite,hoehe,left,top,x:cfg.mitten.map(v=>left+v*z)}
}
function wahlR(x,y){
 if(!daR)return 0;
 const {breite,hoehe,left,top,x:liste}=rasterR();
 if(x<left||x>left+breite||y<top||y>top+hoehe+33*px)return 0;
 let i=0;
 while(i<liste.length-1&&x>(liste[i]+liste[i+1])*.5)i++;
 if(abs(x-liste[i])>min(breite*.24,max(24*px,breite*.116)))return 0;
 return i+1
}
function init(){
 knob('x',{format:v=>v?'Probe '+v:'Wählen'});
 fotoR=new Image();fotoR.onload=()=>{
  if(fotoR.naturalWidth!==cfg.groesse[0]||fotoR.naturalHeight!==cfg.groesse[1])throw new Error('Messstellen und Aufnahme haben verschiedene Maße.');
  daR=true;invalidate()
 };fotoR.onerror=()=>{throw new Error('Foto der Proben fehlt.')};fotoR.src=plus.asset('reihe');
 interact((x,y)=>wahlR(x,y)?{vor:val('x')}:false,
  (x,y)=>{const i=wahlR(x,y);if(i&&val('x')!==i)entered('x',i)},
  p=>{if(p.abbruch&&plus.live)entered('x',p.k.vor)},true)
}
function textR(v){
 const a=cfg.mess;
 return !v?'Über die Proben streichen':a?a.groesse+' · '+a.werte[v-1]+(a.einheit?' '+a.einheit:''):'Probe '+v
}
function sync(){
 zustandR=antwortbild(plus,zustandR);
 const i=zustandR.daten[0];
 el.setAttribute('aria-label',cfg.alt+' '+(i?'Angewählt ist Probe '+i+'. ':'')+textR(i)+(plus.open?' Lösung. '+cfg.kurz:''))
}
function paint(){
 if(!daR)return false;
 const {breite,hoehe,left,top,x}=rasterR(),n=zustandR.daten[0],anzeige=plus.open&&!zustandR.weiter;
 const farbe=anzeige?gruen():warm(),y=top+hoehe;
 ctx.drawImage(fotoR,...cfg.feld,left,top,breite,hoehe);
 for(let i=0;i<x.length;i++){
  const aktiv=i+1===n,c=aktiv?farbe:quiet,u=x[i];
  if(aktiv){
   curve([[u,y+1*px],[u-5*px,y+8*px],[u+5*px,y+8*px],[u,y+1*px]],farbe,1,farbe);
   glow(u,y+20*px,20*px,farbe,.24)
  }
  caption(String(i+1),u,y+20*px,c,16,'center',aktiv?770:510,29*px)
 }
 const detail=anzeige&&cfg.mess;
 if(detail){
  caption(cfg.mess.groesse+(cfg.mess.einheit?' in '+cfg.mess.einheit:''),W/2,y+41*px,quiet,14,'center',500,W*.97);
  x.forEach((v,i)=>caption(String(cfg.mess.werte[i]),v,y+59*px,i+1===n?farbe:ink,15,'center',i+1===n?710:530,breite*.148))
 }else caption(textR(n),W/2,y+47*px,n?ink:quiet,16,'center',600,W*.964);
 if(plus.open)caption(cfg.kurz,W/2,H-10*px,gruen(),16,'center',680,W*.965);
 else if(cfg.mess)caption('Modellwerte',W/2,H-10*px,quiet,14,'center',500,W*.965);
 return false
}
