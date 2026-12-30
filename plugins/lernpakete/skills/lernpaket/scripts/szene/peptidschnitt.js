// Ein einziger Schnitt pro Versuch. An der Skala und im Modell dieselben Positionen.
let antwortP=null,stelleP=0,dauerP=0;
function trennenP(f,j){
 return {a:f.slice(0,j||f.length),b:j?f.slice(j):[]}
}
function platzP(n,w,h){
 const schritt=w*.96/n;
 return {X:i=>w*.02+schritt*(i+.5),B:i=>w*.02+schritt*i,Y:h*.452,r:min(schritt*.396,h*.112),index:x=>clamp(round((x-w*.02)/schritt),1,n-1)}
}
function init(){
 knob('x',{format:v=>v?cfg.folge[v-1]+' | '+cfg.folge[v]:'Wählen'});
 interact((x,y)=>y>H*.132&&y<H*.81,(x,y)=>{const a=platzP(cfg.folge.length,W,H);plus.set('x',a.index(x))},null,true)
}
function sync(){
 antwortP=antwortbild(plus,antwortP);
 const v=antwortP.daten[0];
 if(v!==stelleP){dauerP=0;stelleP=v}
 const {a,b}=trennenP(cfg.folge,v);
 el.setAttribute('aria-label','Vom N- zum C-Ende. '+cfg.folge.join(', ')+'. '+(v?'Getrennt in '+a.join('–')+' und '+b.join('–')+'. ':'')+(plus.open?'Lösung. '+cfg.kurz:''))
}
function zangeP(x,y,u,r){
 const v=mix(quiet,white,.43);
 ctx.save();ctx.translate(x,y);ctx.scale(r,r);
 for(const a of [-1,1]){
  ctx.save();ctx.rotate((.11+.30*(1-u))*a);
  line(0,-16,0,10,alpha(black,.51),4.6);line(0,-16,0,10,v,3);
  ring(0,14,4.7,a===1?turq:azure,2.7);ctx.restore()
 }
 ball(0,0,2.9,gold);ctx.restore()
}
function paint(t,dt){
 const n=cfg.folge.length,g=platzP(n,W,H),v=stelleP,{a,b}=trennenP(cfg.folge,v);
 dauerP=calm||plus.open||!v?1:min(1,dauerP+dt*3.1);
 const u=1-pow(1-dauerP,3);
 const w=light?mix(gold,ink,.57):mix(gold,white,.14);
 const y=i=>g.Y+(v?i<v?-1:1:0)*H*.102*u+(i%2===0?-1:1)*H*.021;
 const z=light?mix(good,ink,.54):mix(good,white,.16);
 caption('N-Ende',W*.024,14*px,ink,15,'left',625,W*.28);
 caption('C-Ende',W*.976,14*px,ink,15,'right',625,W*.28);
 line(W*.31,14*px,W*.68,14*px,quiet,1.4*px);
 curve([[W*.68-7*px,10*px],[W*.68,14*px],[W*.68-7*px,18*px]],quiet,1.7*px);
 for(let i=1;i<n;i++){
  const x=g.B(i),aktiv=v===i;
  if(!aktiv){
   line(g.X(i-1),y(i-1),g.X(i),y(i),alpha(black,.62),7*px);
   line(g.X(i-1),y(i-1),g.X(i),y(i),mix(quiet,white,.3),4.3*px);
   dot(x,(y(i-1)+y(i))/2,2.8*px,ink)
  }else{
   glow(x,g.Y,g.r*1.52,gold,.17);
   line(x,H*.26,x,H*.68,alpha(w,.92),1.5*px,[3*px,3*px])
  }
 }
 for(let i=0;i<n;i++){
  const x=g.X(i),l=y(i),c=!v||i<v?mix(turq,azure,.48):mix(orange,gold,.65),r=g.r;
  ring(x,l,r,alpha(black,.44),2*px);
  ball(x,l,r,c,true);
  caption(cfg.folge[i],x,l+px,black,15,'center',700,r*1.73)
 }
 if(v){
  const x=g.B(v);
  zangeP(x,H*.20,u,min(g.r/24,1.45));
  caption('H₂O',x,H*.713,w,14,'center',610,W*.2)
 }
 const zaehlen=q=>q+(q===1?' Rest':' Reste');
 caption(v?zaehlen(a.length)+' + '+zaehlen(b.length):'Wähle die Bindung',W*.5,H-37*px,ink,15,'center',640,W*.94);
 caption(plus.open?cfg.kurz:'Tippen oder die Trennung ziehen',W*.5,H-12*px,plus.open?z:quiet,14,'center',565,W*.97);
 return dauerP<1
}
