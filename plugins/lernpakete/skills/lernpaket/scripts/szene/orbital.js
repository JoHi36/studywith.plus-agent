// Reelle, normierte Wasserstofforbitale. Ortskoordinaten in Bohr-Radien.
// Die Punkte sind Stichproben der Dichte für ein einzelnes Elektron.
function wasserstoffOrbital(name){
 const kennungen=['1s','2s','2pz','3dxz','3dz2'],i=kennungen.indexOf(name);
 if(i<0)throw new RangeError('Orbital');
 const wurzel=Math.sqrt,kreis=Math.PI,e=Math.exp;
 const n=[1,2,2,3,3][i],l=[0,0,1,2,2][i];
 function psi(x,y,z){
  if(!(Number.isFinite(x)&&Number.isFinite(y)&&Number.isFinite(z))||Math.max(Math.abs(x),Math.abs(y),Math.abs(z))>10000)throw new RangeError('Ort');
  const q=x*x+y*y+z*z,r=wurzel(q);
  if(!i)return e(-r)/wurzel(kreis);
  if(i<3)return (i===1?2-r:z)*e(-r/2)/(4*wurzel(2*kreis));
  return (i===3?wurzel(2)*x*z:(3*z*z-q)/wurzel(6))*e(-r/3)/(81*wurzel(kreis))
 }
 function radial(r){
  if(!Number.isFinite(r)||r<0||r>10000)throw new RangeError('Radius');
  if(!i)return 4*r*r*e(-2*r);
  if(i===1)return r*r*(2-r)**2*e(-r)/8;
  if(i===2)return r**4*e(-r)/24;
  return (2/3)**7*r**6*e(-2*r/3)/720
 }
 function wolke(anzahl,start){
  if(!Number.isInteger(anzahl)||anzahl<1||anzahl>32768||!Number.isInteger(start)||start<0||start>4294967295)throw new RangeError('Punktzahl oder Startwert');
  let s=start;
  function zufall(){s=(Math.imul(1664525,s)+1013904223)>>>0;return (s+.5)/4294967296}
  const dr=.025,m=2400,cdf=[0],punkte=[];
  for(let j=0;j<m;j++)cdf.push(cdf[j]+radial((j+.5)*dr)*dr);
  for(let j=0;j<anzahl;j++){
   let a=0,b=m,u=zufall()*cdf[m];
   while(b-a>1){let h=(a+b)>>1;if(cdf[h]<=u)a=h;else b=h}
   const r=(a+(u-cdf[a])/(cdf[b]-cdf[a]))*dr;
   let x,y,z,ok=false;
   for(let versuch=0;versuch<256;versuch++){
    z=zufall()*2-1;
    const winkel=zufall()*2*kreis,v=wurzel(1-z*z);
    x=v*Math.cos(winkel);y=v*Math.sin(winkel);
    const f=i<2?1:i===2?z:i===3?2*x*z:(3*z*z-1)/2;
    if(zufall()<f*f){ok=true;break}
   }
   if(!ok||!Number.isFinite(r))throw new RangeError('Ziehung');
   const vorzeichen=Math.sign(psi(r*x,r*y,r*z));
   punkte.push([r*x,r*y,r*z,vorzeichen])
  }
  return punkte
 }
 return {name,n,l,psi,radial,wolke}
}
