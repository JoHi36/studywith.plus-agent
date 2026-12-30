let auswahl=0;
function mass(){
 const w=min(W,420),x=(W-w)*.5;
 return [x,w,(H-72*px)/230]
}
const position=u=>(u-cfg.von)/(cfg.bis-cfg.von);
function init(){
 knob('weite',{format:n=>dec(n)+' '+(n===1?cfg.einzeln:cfg.einheit)});
 interact((x,y)=>true,(x,y,p)=>{
  const [offset,w]=mass();
  const t=clamp(((x-offset)/w*340-24)/292);
  adjust('weite',(t-position(cfg.anker))/(1-position(cfg.anker)))
 },null,true)
}
function sync(){
 auswahl=val('weite');
 const leg=cfg.legende;
 el.setAttribute('aria-label',cfg.achse+'. '+cfg.spuren.map(([titel,a,b])=>titel+'. '+leg[0]+' '+a+', '+leg[1]+' '+b+'.').join(' ')+' Markierung von '+cfg.anker+' bis '+(cfg.anker+auswahl)+'.'+(plus.open?' Lösung. '+cfg.aufloesung:''))
}
function paint(t,dt){
 const [x0,w,h]=mass(),X=u=>x0+w*u/340,Y=v=>v*h+3*px+(v===219?max(0,17*px-23*h):0);
 const c={ink,kalt:mix(blue,ink,light?.53:.23),gruen:mix(petrol,ink,light?.39:.18)};
 const punkt=(u,v,col,r)=>{if(r)curve([[u,v-7],[u+7,v],[u,v+7],[u-7,v],[u,v-7]],col,.7,col);else dot(u,v,6.1,col)};
 for(const [art,...d] of cfg.zeichen){
  if(art==='t'){
   const [s,x,y,k,g,a,f]=d;
   caption(s,X(x),Y(y),c[k],g,a==='start'?'left':'center',f,(y===14?138:y===196?52:303)*w/340)
  }else if(art==='l'){
   const [x,y,a,b,k,z,p]=d;line(X(x),Y(y),X(a),Y(b),alpha(c[k],p),z)
  }else punkt(X(d[0]),Y(d[1]),c[d[2]],art==='d')
 }
 const a=X(24+292*position(cfg.anker)),z=n=>X(24+292*position(cfg.anker+n)),b=z(auswahl);
 const r=H-42*px,k=mix(gold,ink,light?.50:.12),zu=mix(good,ink,light?.53:.15);
 ctx.save();
 ctx.globalCompositeOperation='destination-over';
 const d=linear(0,Y(42),0,Y(175),[alpha(gold,.02),alpha(gold,.14)]);
 ctx.fillStyle=d;ctx.fillRect(a,Y(42),b-a,Y(175)-Y(42));ctx.restore();
 const spur=(x,farbe,d,m=[])=>{line(x,Y(66),x,Y(100),farbe,d,m);line(x,Y(135),x,Y(175),farbe,d,m)};
 spur(a,alpha(ink,.55),1.6,[3,5]);spur(b,k,2.1,[4,4]);
 line(a,r,b,r,k,2.6);line(a,r-6,a,r+6,k,2.6);line(b,r-6,b,r+6,k,2.6);
 if(abs(b-a)>24){line(b-6,r-4,b,r,k,2.3);line(b-6,r+4,b,r,k,2.3)}
 if(plus.open){
  const u=z(result('weite').expected);
  spur(u,zu,2.3);
  ring(u,r,10.5,zu,2.4);
  caption(cfg.aufloesung,W/2,H-12*px,zu,16,'center',675,W-8*px);
 }else caption(dec(cfg.anker)+' → '+dec(cfg.anker+auswahl),W/2,H-12*px,k,15,'center',650);
 return false
}
