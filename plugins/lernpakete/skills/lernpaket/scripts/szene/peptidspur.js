// Orthogonale Drehung eines Bandmodells aus belegten Cα- und Peptidkoordinaten.
function peptidProjektionN(m,rad,links,oben,breit,hoch){
 const alpha=m.art==='alpha',anf=m.start,f=m.feld,li=f.length-1,cs=cos(rad),sn=sin(rad);
 const ort=([x,y,z])=>[x,-(cs*y-sn*z),sn*y+cs*z];
 const flach=f.flat(2).map(ort);
 const l=min(...flach.map(p=>p[0]))-1.18,r=max(...flach.map(p=>p[0]))+1.18;
 const y1=min(...flach.map(p=>p[1]))-1.7,y2=max(...flach.map(p=>p[1]))+1.7;
 const s=min(breit/(r-l),hoch/(y2-y1));
 const ausgabe=([x,y,z])=>[links+breit*.5+s*(x-(l+r)*.5),oben+hoch*.5+s*(y-(y1+y2)*.5),z*s];
 const bild=p=>ausgabe(ort(p)),ca=f.map(t=>t.map(r=>bild(r[0])));
 const u=f[0][m.co-anf[0]];
 const o=bild(u[2]),c=bild(u[1]),a=bild(u[0]);
 const enden=m.nh.map(v=>{
  const id=v-anf[li],q=f[li][id];
  return {j:v,n:bild(q[3]),ca:bild(q[0]),c:bild(f[li][id-1][1])}
 });
 return {s,alpha,ca,c,o,a,enden}
}
function peptidZeichnenN(g,rollen){
 const {s,ca,o,c,a,enden}=g;
 const diff=(a,b)=>a.map((v,i)=>v-b[i]),plusM=(a,b,r=1)=>a.map((v,i)=>v+b[i]*r);
 const kreuz=(a,b)=>a.map((_,i)=>a[(i+1)%3]*b[(i+2)%3]-a[(i+2)%3]*b[(i+1)%3]);
 const norm=u=>{const h=hypot(...u)||1;return u.map(v=>v/h)};
 const mittel=(a,b,t)=>a.map((x,j)=>lerp(x,b[j],t));
 const szene=[];
 for(let gruppe=0;gruppe<ca.length;gruppe++){
  const roh=ca[gruppe],n=roh.length-1;
  const punkte=roh.map((p,i)=>i===0||i===n?p:mittel(p,mittel(roh[i-1],roh[i+1],.5),g.alpha?.18:.48));
  const K=i=>punkte[clamp(i,0,n)];
  const spline=t=>{
   const i=floor(t),z=t-i,l=K(i-1),a=K(i),b=K(i+1),r=K(i+2);
   return a.map((v,j)=>.5*(2*v+z*((b[j]-l[j])+z*(2*l[j]-5*v+4*b[j]-r[j]+z*(-l[j]+3*v-3*b[j]+r[j])))))
  };
  let links=null,rechts=null,alt=null;
  for(let i=0;i<=n*12;i++){
   const t=i/12,p=spline(t),v=norm(diff(spline(min(n,t+.09)),spline(max(0,t-.09))));
   const quer=g.alpha?[1,0,0]:norm(diff(mittel(ca[0][0],ca[0][ca[0].length-1],.5),mittel(ca[1][0],ca[1][ca[1].length-1],.5)));
   const seite=norm(kreuz(kreuz(v,quer),v));
   const w=s*(g.alpha?.91:1.04)*(t>n-1?1.87*(n-t):1);
   const u=plusM(p,seite,w),b=plusM(p,seite,-w);
   if(i>0){
    const normal=norm(kreuz(v,seite)),nz=normal[2],f=abs(normal[0]*-.23+normal[1]*-.44+nz*.87);
    const quell=rollen[gruppe],basis=mix(quell,black,clamp(.17+.51*(1-f)-p[2]/(s*34),.03,.79));
    const grauz=mix(basis,white,.14+.32*f),glanz=mix(grauz,white,.17+.36*pow(f,4));
    const start=mittel(links,u,.5),end=mittel(rechts,b,.5);
    const k=mittel(start,end,.5);
    const farbe=linear(start[0],start[1],end[0],end[1],nz<0?[basis,grauz,basis]:[basis,glanz,grauz,basis]);
    const links0=links,rechts0=rechts,vr=[links0,u,b,rechts0,links0];
    szene.push({z:k[2],draw:()=>{
     curve(vr,farbe,.54*px,farbe);
     line(links0[0],links0[1],u[0],u[1],alpha(glanz,.82),1.25*px);
     line(rechts0[0],rechts0[1],b[0],b[1],alpha(black,.42),.9*px)
    }})
   }
   links=u;rechts=b;alt=p
  }
  if(alt){
   const ton=rollen[gruppe],r=max(1.7*px,.25*s),p=punkte[0];
   szene.push({z:p[2],draw:()=>ball(p[0],p[1],r,ton)})
  }
 }
 for(const e of szene.sort((a,b)=>a.z-b.z))e.draw();
 const stab=(u,v,d=1)=>{
  line(u[0],u[1],v[0],v[1],alpha(black,.47),4.8*px*d);
  line(u[0],u[1],v[0],v[1],mix(quiet,white,.34),2.7*px*d)
 };
 stab(a,c);stab(c,o);
 for(const p of enden){stab(p.n,p.ca);stab(p.n,p.c,.83)}
 ball(c[0],c[1],max(3.2*px,s*.28),mix(quiet,white,.33));
}
