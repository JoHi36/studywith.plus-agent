let blickD=null,daD=0,bilderD=[],orteD=[[.5,.5],[.5,.5]];
function ortD(i){
 return {x:W*(i?.744:.256),y:H*.447,r:min(.228*W,.305*H)}
}
function punktD(x,y){
 if(daD!==2)return -1;
 for(let i=0;i<2;i++){
  const o=ortD(i);
  if(hypot(x-o.x,y-o.y)<=o.r||abs(x-o.x)<o.r&&abs(y-H*.827)<18*px)return i
 }
 return -1
}
function fensterD(i,fokus){
 const [x,y,d]=cfg.bilder[i].feld;
 if(!fokus)return [x,y,d];
 const [u,v]=fokus,s=.5*d;
 return [x+clamp(u*d-.5*s,0,d-s),y+clamp(v*d-.5*s,0,d-s),s]
}
function init(){
 knob('x',{format:v=>v?'Bild '+v:'Wählen'});
 const pfade=[plus.asset('links'),plus.asset('rechts')];
 for(let i=0;i<2;i++){
  const im=new Image();bilderD.push(im);
  im.onload=()=>{
   const [w,h]=cfg.bilder[i].groesse;
   if(im.naturalWidth!==w||im.naturalHeight!==h)throw Error('Aufnahme und Maße passen nicht zusammen.');
   daD++;invalidate()
  };
  im.onerror=()=>{throw Error('Eine Aufnahme des Vergleichs fehlt.')};
  im.src=pfade[i]
 }
 interact((x,y)=>{
  const i=punktD(x,y);
  return i<0?false:{i,vor:val('x'),alt:orteD[i].slice(),punkt:hypot(x-ortD(i).x,y-ortD(i).y)<=ortD(i).r}
 },(x,y,p)=>{
  const k=p.k,i=k.i,o=ortD(i);
  if(k.punkt){
   if(k.vor===i+1)orteD[i]=[clamp(k.alt[0]-(x-p.x)/(4*o.r),.25,.75),clamp(k.alt[1]-(y-p.y)/(4*o.r),.25,.75)];
   else orteD[i]=[clamp(.5+(x-o.x)/(2*o.r),.25,.75),clamp(.5+(y-o.y)/(2*o.r),.25,.75)]
  }else orteD[i]=[.5,.5];
  if(val('x')!==i+1)entered('x',i+1);
  invalidate()
 },p=>{if(p.abbruch&&plus.live){orteD[p.k.i]=p.k.alt;entered('x',p.k.vor);invalidate()}},true)
}
function sync(){
 blickD=antwortbild(plus,blickD);
 const n=blickD.daten[0];
 if(!n)orteD=[[.5,.5],[.5,.5]];
 el.setAttribute('aria-label',cfg.zeile+'. '+cfg.bilder.map((b,i)=>'Bild '+(i+1)+'. '+b.alt).join(' ')+(n?' Vergrößert ist Bild '+n+'.':'')+(plus.open?' Lösung. '+cfg.kurz:''))
}
function paint(){
 if(daD!==2)return false;
 const n=blickD.daten[0],anzeige=plus.open&&!blickD.weiter;
 const farbe=anzeige?mix(good,ink,light?.48:.2):mix(gold,ink,light?.55:.1);
 caption(cfg.zeile,W/2,H*.065,ink,16,'center',645,W*.98);
 for(let i=0;i<2;i++){
  const aktiv=i+1===n,{x,y,r}=ortD(i);
  const [a,b,d]=fensterD(i,aktiv?(anzeige?[.5,.5]:orteD[i]):null);
  ctx.save();ctx.beginPath();ctx.arc(x,y,r,0,T);ctx.clip();
  ctx.drawImage(bilderD[i],a,b,d,d,x-r,y-r,2*r,2*r);ctx.restore();
  if(aktiv)ring(x,y,r+2.6*px,farbe,1.65*px);
  caption(aktiv?'Bild '+(i+1)+' · 2×':'Bild '+(i+1),x,H*.827,aktiv?farbe:ink,15,'center',aktiv?690:540,.444*W)
 }
 caption(plus.open?cfg.kurz:n?'Im Bild ziehen · Ausschnitt bewegen':'Bild antippen · 2× vergrößern',W/2,H-10*px,plus.open?farbe:quiet,14,'center',plus.open?650:510,W*.965);
 return false
}
