let reihe=0;
const kennung=n=>n>0?'ABC'[n-1]:'Wählen';
const hoehe=()=>max(1,H-40*px)/234;
const treffpunkt=(x,y)=>clamp(1+round((y/hoehe()-55)/48),1,3);
function init(){
 knob('zeile',{format:kennung});
 interact((x,y)=>y>=31*hoehe()&&y<=175*hoehe()?true:false,
 (x,y)=>adjust('zeile',treffpunkt(x,y)/3),null,true)
}
function sync(){
 reihe=val('zeile');
 let s=cfg.beschreibung+(reihe?' Gewählt ist '+kennung(reihe)+'.':' Noch keine Wahl.');
 if(plus.open)s+=' Lösung '+kennung(result('zeile').expected)+'.';
 el.setAttribute('aria-label',s)
}
function paint(){
 const w=min(W,428),h=hoehe(),X=u=>(W-w)*.5+u*w/340,Y=v=>v*h;
 const c={ink,kalt:mix(blue,ink,light?.57:.28),gruen:mix(petrol,ink,light?.4:.33)};
 const ziel=mix(good,ink,light?.55:.18),griff=mix(gold,ink,light?.49:.18);
 for(const [art,...d]of cfg.zeichen){
  if(art==='t'){
   const [s,x,y,k,g,a,f]=d;
   caption(s,X(x),Y(y),c[k],g,'center',f,(y===15?122:y===190?54:x===21?26:326)*w/340)
  }else if(art==='l'){
   const [x,y,a,b,k,z,p]=d;
   if(p===.11){
    ctx.fillStyle=alpha(c[k],p);ctx.fillRect(X(x-z*.5),Y(y),z*w/340,Y(b-y))
   }else line(X(x),Y(y),X(a),Y(b),alpha(c[k],p),z)
  }else{
   const u=X(d[0]),v=Y(d[1]),col=c[d[2]];
   if(art==='d')curve([[u,v-7],[u+7,v],[u,v+7],[u-7,v],[u,v-7]],col,.7,col);else dot(u,v,6.1,col)
  }
 }
 const row=n=>Y(55+48*(n-1));
 if(reihe)ring(X(21),row(reihe),min(15*w/340,18*h),griff,2.1);
 const info=n=>{const [a,b]=cfg.daten[n-1];return kennung(n)+'  '+a+' → '+b+' '+cfg.einheit};
 if(plus.open){
  const r=result('zeile'),n=r.expected;
  line(X(6),row(n)+15*h,X(36),row(n)+15*h,ziel,2.8);
  caption((r.answered&&r.answered!==n?kennung(r.answered)+' gewählt · ':'')+'Lösung '+info(n),W/2,H-13*px,ziel,16,'center',640,W-6*px)
 }else caption(reihe?info(reihe):'Messreihe antippen',W/2,H-13*px,reihe?ink:quiet,16,'center',610,W-6*px);
 return false
}
