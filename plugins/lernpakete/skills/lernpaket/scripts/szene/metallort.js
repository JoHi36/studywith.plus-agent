// Messbare Koordinationskontakte. Keine zusätzlichen Bedienelemente in der Szene.
const mZ=cfg.stoff;
let blickZ=[...mZ.blick],gewZ=0;
function ortZ(){
 const a=lageM(mZ,...blickZ,W/2,H*.5-10*px,W-21*px,H-82*px);
 // Kurze Dreifachbindungen am Liganden mit kleinerem Kugelradius freistellen.
 for(const [i,j,z]of mZ.bindungen)if(z===3){
  for(const k of [i,j])a.punkte[k].r=(a.punkte[k].e==='C'?.354:.385)*a.s
 }
 return a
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
 const t=cfg.orte[i-1];
 if(cfg.zweites){
  const m=[t.abstand,t.abstand2].filter(v=>v!==null);
  if(!m.length)return t.merkmal+' · '+(t.atom===cfg.metall?cfg:cfg.zweites).partner.length+' Kontakte im Bild';
  return t.merkmal+' · '+m.map(k=>dec(k,2)).join(' / ')+' Å'
 }
 return t.merkmal+(t.abstand?' · '+dec(t.abstand,2)+' Å':' · '+cfg.partner.length+' Kontakte')
}
function sync(){
 gewZ=val('x');
 el.setAttribute('aria-label',cfg.titel+'. '+cfg.beschreibung+'. '+cfg.orte.map((u,j)=>(j+1)+'. '+titelZ(j+1)).join('. ')+'. Auswahl '+(gewZ?titelZ(gewZ):'offen')+(plus.open?'. Lösung. '+cfg.kurz:''))
}
function paint(){
 const ort=ortZ(),p=ort.punkte,q=p[cfg.metall],ziel=plus.open?result('x').expected:0;
 const platz=i=>p[cfg.orte[i-1].atom],kalt=mix(turq,ink,light?.57:.19),aktiv=mix(gold,ink,light?.55:.15),gut=mix(good,ink,light?.52:.16);
 const marke=(i,c)=>{
  const a=platz(i),verdeckt=griffZ(ort,a.x,a.y)!==i;
  ctx.setLineDash(verdeckt?[4*px,3*px]:[]);ring(a.x,a.y,a.r+3.3*px,c,2.1*px);ctx.setLineDash([])
 };
 const verbindungen=cfg.zweites?[cfg,cfg.zweites]:[cfg];
 for(const c of verbindungen)for(const i of c.partner){
  const u=p[i],m=p[c.metall],aktiviert=(ziel||gewZ)&&(platz(ziel||gewZ)===u||platz(ziel||gewZ)===m);
  line(u.x,u.y,m.x,m.y,alpha(aktiviert?(ziel?gut:aktiv):kalt,.85),2.3*px,[3*px,3*px])
 }
 caption(cfg.titel,W/2,12*px,ink,16,'center',645,W-10*px);
 if(gewZ){const a=platz(gewZ);glow(a.x,a.y,a.r+19*px,aktiv,.49)}
 kugelbildM(mZ,ort);
 // Fe und S haben ähnliche Goldtöne. Im gemeinsamen Modell auch ohne Farbe unterscheiden.
 if(p.some(u=>u.e==='S')&&p.some(u=>u.e==='Fe')){
  for(const u of p){
   if(u.e!=='S'&&u.e!=='Fe')continue;
   const rand=(u.e==='Fe'?11:8)*px;
   if(u.r<rand+1.5*px||p.some(v=>v!==u&&v.z+.79*v.r>=u.z+.79*u.r&&hypot(v.x-u.x,v.y-u.y)<v.r+rand))continue;
   caption(u.e,u.x,u.y+px*.5,black,14,'center',700,2*rand-2*px);
  }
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
