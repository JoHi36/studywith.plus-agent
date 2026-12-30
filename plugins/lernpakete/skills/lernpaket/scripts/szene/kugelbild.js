// Erwartet räumliche Koordinaten im selben Maßsystem und eine geprüfte Bindungsliste.
function atomfarbeM(a){
 return {C:mix(quiet,white,light?.17:.31),N:mix(accent,blue,.25),O:mix(bad,orange,.15),I:mix(purple,white,.24),S:gold,P:orange,H:white,Zn:mix(turq,white,.1),Mg:mix(good,white,.16),Ca:mix(purple,white,.08),Fe:mix(orange,gold,.34),Co:mix(purple,white,.21)}[a]
}
function lageM(stoff,rx,ry,cx,cy,weite,hoehe){
 const punkte=stoff.atome.map(([e,x,y,z])=>{
  const v=cos(rx)*y-sin(rx)*z,t=sin(rx)*y+cos(rx)*z;
  return {e,x:cos(ry)*x+sin(ry)*t,y:-v,z:-sin(ry)*x+cos(ry)*t,r:({C:.45,I:.77,O:.54,N:.54,H:.31,S:.59,P:.57,Zn:.71,Mg:.64,Fe:.67,Ca:.79,Co:.69})[e]}
 });
 const grenze=k=>[min(...punkte.map(v=>v[k]-v.r)),max(...punkte.map(v=>v[k]+v.r))];
 const [xl,xr]=grenze('x'),[yo,yu]=grenze('y'),s=min(weite/(xr-xl),hoehe/(yu-yo));
 for(let p of punkte){
  p.x=cx+(p.x-(xl+xr)/2)*s;p.y=cy+(p.y-(yo+yu)/2)*s;p.z*=s;p.r*=s
 }
 return {punkte,s}
}
function kugelbildM(stoff,lage,akzent=null,stereo=false){
 const {punkte,s}=lage,schicht=[];
 const grund=mix(quiet,white,light?.05:.28),dunkel=mix(grund,black,.55),hell=mix(grund,white,.6);
 for(let [i,j,zahl] of stoff.bindungen){
  const u=punkte[i],v=punkte[j],dx=v.x-u.x,dy=v.y-u.y,d=max(.01,hypot(dx,dy));
  const mark=akzent&&(akzent.art==='methyl'?(akzent.punkte.includes(i)||akzent.punkte.includes(j)):zahl===2&&akzent.punkte.includes(i)&&akzent.punkte.includes(j));
  const ux=-dy/d,uy=dx/d,breit=s*(zahl===1?(mark?.33:.26):.145);

  if(stereo&&v.e==='H'&&abs(v.z-u.z)>.17*s){
   const vor=v.z>u.z;
   const xs=vor?26:3,anfang=min(.46*d,vor?.29*s:.41*s),ende=max(anfang+.02*s,d-(vor?.20:.295)*s);
   for(let h=0;h<xs;h++){
    const f=h/(xs-1),k=lerp(anfang,ende,f),r=(.022+.193*f)*s;
    const a=u.x+k*dx/d,b=u.y+k*dy/d;
    schicht.push({z:lerp(u.z,v.z,k/d),steg:[a-r*ux,b-r*uy,a+r*ux,b+r*uy,vor?mix(azure,ink,light?.60:.14):ink,vor?max(1.05*px,(ende-anfang)*.067):max(.95*px,.046*s)]})
   }
   continue
  }
  for(let m=0;m<zahl;m++){
   const off=(m-(zahl-1)*.5)*s*.31;
   const a=u.x+ux*off,b=u.y+uy*off,x=v.x+ux*off,y=v.y+uy*off;
   const band=linear(a-ux*breit/2,b-uy*breit/2,a+ux*breit/2,b+uy*breit/2,mark?[mix(akzent.farbe,black,.55),mix(akzent.farbe,white,.62),akzent.farbe,mix(akzent.farbe,black,.42)]:[dunkel,hell,grund,dunkel]);
   for(let h=0;h<4;h++)schicht.push({z:lerp(u.z,v.z,(h+.5)*.25),steg:[lerp(a,x,h*.25),lerp(b,y,h*.25),lerp(a,x,(h+1)*.25),lerp(b,y,(h+1)*.25),band,breit]})
  }
 }
 for(let n=0;n<punkte.length;n++){
  const v=punkte[n];schicht.push({z:v.z+.79*v.r,kugel:v,ton:akzent&&akzent.punkte.includes(n)?akzent.farbe:null})
 }
 schicht.sort((a,b)=>a.z-b.z);
 ctx.save();ctx.lineCap='round';
 for(const item of schicht){
  if(item.steg){line(...item.steg);continue}
  const {x,y,z,r,e}=item.kugel;
  const basis=item.ton||atomfarbeM(e),licht=mix(basis,black,round(clamp(-z/(s*18),0,.22)*12)/12);
  const k=stereo?r*(e==='H'?.81:e==='C'?.82:.94):r;
  ring(x,y,k,alpha(black,.44),min(k*.14,1.3*px));ball(x,y,k,licht)
 }
 ctx.restore()
}
