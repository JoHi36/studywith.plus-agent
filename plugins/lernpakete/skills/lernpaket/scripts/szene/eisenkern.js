// Fe-S-Kanten im Würfel und gestrichelte Außenkontakte. Keine zusätzlichen Bedienelemente in der Szene.
const mZ=cfg.stoff;
let blickZ=[...mZ.blick],gewZ=0;
function ortZ(){
 return lageM(mZ,...blickZ,W/2,H*.5-10*px,W-21*px,H-82*px)
}
function griffZ(ort,x,y){
 const p=ort.punkte;
 const deckung=p.map((v,i)=>({i,z:v.z+.79*v.r,d:hypot(v.x-x,v.y-y)-v.r})).filter(t=>t.d<=0).sort((a,b)=>b.z-a.z);
 if(deckung.length)return cfg.orte.findIndex(t=>t.atom===deckung[0].i)+1;
 const nah=[];
 for(let [j,u] of cfg.orte.entries()){
  const a=p[u.atom],d=hypot(a.x-x,a.y-y)-a.r;
  if(d>8*px)continue;
  if(p.some((v,i)=>i!==u.atom&&v.z+.79*v.r>a.z+.79*a.r+.01&&hypot(v.x-a.x,v.y-a.y)<v.r))continue;
  nah.push(j+1)
 }
 return nah.length===1?nah[0]:0
}
function init(){
 knob('x',{format:v=>v?cfg.orte[v-1].merkmal:'Wählen'});
 tippUndZug((x,y)=>y>=18*px&&y<=H-38*px?{b:[...blickZ],n:griffZ(ortZ(),x,y)}:false,
 (p,u,v)=>{blickZ=[p.b[0]+v*.023/px,p.b[1]+u*.023/px]},
 p=>{if(p.n)adjust('x',(gewZ===p.n?0:p.n)/cfg.orte.length)},
 (p,m,ab)=>{if(m&&ab)blickZ=p.b})
}
function titelZ(i){
 if(!i)return 'Tippen wählt · Ziehen dreht';
 const t=cfg.orte[i-1],s=t.atom;
 if(s<4)return t.merkmal+' · '+(cfg.kontakte.some(([a])=>a===s)?'Außenkontakt':'kein Außenkontakt');
 if(s<8)return t.merkmal+' · Fe '+mZ.bindungen.filter(k=>k.slice(0,2).includes(s)).map(([a,b])=>min(a,b)+1).sort().join(', ');
 const k=cfg.kontakte.find(([a,b])=>b===s);
 return t.merkmal+(k?' · Fe '+(k[0]+1)+' · '+dec(hypot(...mZ.atome[s].slice(1).map((u,j)=>u-mZ.atome[k[0]][j+1])),2)+' Å':' · kein Fe-Kontakt')
}
function sync(){
 gewZ=val('x');
 el.setAttribute('aria-label',cfg.titel+'. '+cfg.beschreibung+'. '+cfg.orte.map((u,j)=>(j+1)+'. '+titelZ(j+1)).join('. ')+'. Auswahl '+(gewZ?titelZ(gewZ):'offen')+(plus.open?'. Lösung. '+cfg.kurz:''))
}
function paint(){
 const ort=ortZ(),p=ort.punkte,ziel=plus.open?result('x').expected:0;
 const platz=i=>p[cfg.orte[i-1].atom],kalt=mix(turq,ink,light?.57:.19),aktiv=mix(gold,ink,light?.55:.15),gut=mix(good,ink,light?.52:.16);
 const marke=(i,c)=>{
  const a=platz(i),verdeckt=griffZ(ort,a.x,a.y)!==i;
  ctx.setLineDash(verdeckt?[4*px,3*px]:[]);ring(a.x,a.y,a.r+3.3*px,c,2.1*px);ctx.setLineDash([])
 };
 caption(cfg.titel,W/2,12*px,ink,16,'center',645,W-10*px);
 if(gewZ){const a=platz(gewZ);glow(a.x,a.y,a.r+19*px,aktiv,.49)}
 kugelbildM(mZ,ort);
 for(const [e,i] of cfg.kontakte){
  const u=p[i],q=p[e],aktiviert=gewZ&&(platz(gewZ)===u||platz(gewZ)===q);
  const a=u.x-q.x,b=u.y-q.y,d=hypot(a,b),l=d-u.r-q.r;
  if(l<2*px)continue;
  const n=max(1,round(l/(5.5*px)));
  for(let j=0;j<n;j++){
   const h=(q.r+l*(j+.50)/n)/d,x=q.x+h*a,y=q.y+h*b;
   if(p.some((v,k)=>k!==e&&k!==i&&v.z+.79*v.r>lerp(q.z,u.z,h)&&hypot(v.x-x,v.y-y)<v.r))continue;
   const s=.24*l/(n*d),ax=x-s*a,ay=y-s*b,bx=x+s*a,by=y+s*b;
   line(ax,ay,bx,by,alpha(light?white:black,.82),4*px);
   line(ax,ay,bx,by,aktiviert?aktiv:kalt,2.4*px)
  }
 }
 for(let i=0;i<4;i++){
  const q=p[i];
  if(p.some((v,j)=>j!==i&&v.z+.79*v.r>q.z+.79*q.r&&hypot(v.x-q.x,v.y-q.y)<v.r+.48*q.r))continue;
  ring(q.x,q.y,q.r,alpha(mix(turq,black,.57),.85),1.25*px);
  caption(String(i+1),q.x,q.y+.7,black,14,'center',700,q.r*1.35)
 }
 for(let i=0;i<cfg.orte.length;i++){
  const a=platz(i+1);if(griffZ(ort,a.x,a.y)!==i+1||a.e==='Fe')continue;
  ring(a.x,a.y,a.r+2*px,alpha(ink,light?.57:.65),1*px)
 }
 if(gewZ&&gewZ!==ziel)marke(gewZ,aktiv);
 if(ziel)marke(ziel,gut);
 caption(titelZ(ziel||gewZ),W/2,H-33*px,ziel?gut:gewZ?aktiv:ink,15,'center',655,W-10*px);
 if(ziel)caption(cfg.kurz,W/2,H-11*px,gut,14,'center',560,W-10*px);
 else {
  const keys=[...new Set(mZ.atome.map(t=>t[0]))].sort();
  const dx=min((W-10*px)/keys.length,54*px);
  for(let i=0;i<keys.length;i++){
   const x=W/2+(i-(keys.length-1)/2)*dx,y=H-11*px;
   ball(x-8*px,y,5.8*px,atomfarbeM(keys[i]));caption(keys[i],x+2*px,y,ink,14,'left',590,dx-18*px)
  }
 }
 return false
}
