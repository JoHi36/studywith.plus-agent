// An einen möglichen Akzeptor verschieben. Vor der Wertung bleibt die Zuordnung eine Hypothese.
let zustandG=null,wahlG=0;
// Elter, horizontaler Versatz, Ebene, Art. Kern und drei Arme der Glc3Man9GlcNAc2-Vorstufe.
const grundG=[[-1,0,0,'GlcNAc'],[0,0,1,'GlcNAc'],[1,0,2,'Man'],[2,-1.15,3,'Man'],[3,-1.15,4,'Man'],[4,-1.15,5,'Man'],[5,-1.15,6,'Glc'],[6,-1.15,7,'Glc'],[7,-1.15,8,'Glc'],[2,1.15,3,'Man'],[9,.40,4,'Man'],[10,.40,5,'Man'],[9,1.90,4,'Man'],[12,1.90,5,'Man']];
function planG(n,w,h,px,v,art){
 const dx=(w-8*px)/n,X=i=>4*px+(i-.5)*dx,r=min(23*px,.45*dx,(h-45*px)*.137),y=h-r-51*px,x=v?X(v):w*.5;
 const kopf=art==='N'?y-r-19*px-(v?0:8*px):27*px+(y-r-30*px)*.51,s=min(19*px,(kopf-25*px)/8.72,w/11),auf=art==='N'?grundG:[[-1,0,0,'GalNAc']];
 const anker=clamp(x,1.8*s,w-2.6*s);
 const punkte=auf.map(([alt,z,k,typ])=>({alt,typ,x:x+(anker-x)*min(1,k/3)+s*z,y:kopf-k*s}));
 return {x,y,X,dx,r,s,punkte,platz:a=>clamp(1+floor((a-4*px)/dx),1,n)}
}
function init(){
 knob('x',{format:v=>v?cfg.folge[v-1]+' '+dec(v):'Wählen'});
 interact(()=>true,(x,y)=>plus.set('x',planG(cfg.folge.length,W,H,px,wahlG,cfg.art).platz(x)),null,true)
}
function sync(){
 zustandG=antwortbild(plus,zustandG);wahlG=zustandG.daten[0];
 el.setAttribute('aria-label',(cfg.art==='N'?'Im ER. Glc₃Man₉GlcNAc₂. ':'Im Golgi-Apparat. Ein GalNAc. ')+'Von N nach C. '+cfg.folge.join(', ')+'. '+(wahlG?'Auswahl '+cfg.folge[wahlG-1]+' '+wahlG+'. ':'')+(plus.open?'Lösung. '+cfg.kurz:''))
}
function paint(){
 const n=cfg.folge.length,{x,y,X,r,s,punkte}=planG(n,W,H,px,wahlG,cfg.art),istN=cfg.art==='N';
 const loesung=plus.open&&!zustandG.weiter,farbe=light?mix(gold,black,.47):gold;
 caption(istN?'ER · 14 Zucker':'Golgi · GalNAc',W/2,11*px,ink,15,'center',645,W-6*px);
 if(wahlG)line(x,punkte[0].y,x,y,loesung?good:farbe,2*px,loesung?[]:[3*px,3*px]);
 if(!istN){
  const k=punkte[0],h=k.y,j=x<W*.5?1:-1,b=clamp(2*r,25*px,49*px);
  if(!loesung){
   line(x,h,x+j*b,h,quiet,2*px);
   caption('UDP',x+j*(b+3*px),h,ink,16,j>0?'left':'right',650,42*px)
  }else{
   const z=(y-r+h+min(15*px,(h-25*px)*.53))*.5;
   caption('O',x+14*px,z,ink,14,'center',700,21*px);
   caption('UDP frei',x+j*(b+6*px),h,quiet,14,j>0?'left':'right',600,69*px)
  }
 }
 for(let i=1;i<n;i++)line(X(i),y,X(i+1),y,quiet,4*px);
 for(let i=1;i<=n;i++){
  const c=X(i);if(i===wahlG){glow(c,y,r*1.72,gold,.34);ring(c,y,r+1.6*px,loesung?good:farbe,1.7*px)}
  ball(c,y,r,i===wahlG?mix(orange,gold,.73):mix(turq,azure,.2));
  caption(cfg.folge[i-1],c,y+px,black,16,'center',710,r*1.86)
 }
 for(const p of punkte)if(p.alt>=0){
  const q=punkte[p.alt];line(p.x,p.y,q.x,q.y,quiet,max(1.5*px,s*.18))
 }
 for(const p of punkte){
  const a=istN?.394*s:min(15*px,(p.y-25*px)*.53),c=p.typ==='Man'?good:p.typ==='GalNAc'?gold:accent;
  if(p.typ==='GlcNAc'||p.typ==='GalNAc'){
   ctx.fillStyle=linear(p.x-a,p.y-a,p.x+a,p.y+a,[mix(c,white,.28),c,mix(c,black,.17)]);ctx.fillRect(p.x-a,p.y-a,2*a,2*a);
   ctx.strokeStyle=alpha(ink,.55);ctx.lineWidth=.85*px;ctx.strokeRect(p.x-a,p.y-a,2*a,2*a)
  }else{ball(p.x,p.y,a,c);ring(p.x,p.y,a,alpha(ink,.56),.81*px)}
 }
 caption('N  →  C',W*.5,H-34*px,quiet,14,'center',650,W*.68);
 caption(plus.open?cfg.kurz:'Zucker zum passenden Rest ziehen',W/2,H-11*px,plus.open?ink:quiet,14,'center',575,W-3*px);
 return false
}
