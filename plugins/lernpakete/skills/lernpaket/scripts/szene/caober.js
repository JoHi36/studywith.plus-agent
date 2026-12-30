// Axialansicht einer räumlichen Cα-Hülle. Alle Punkte rechtsorientiert, +z weist zum Betrachter.
// Zuerst um die vertikale y-Achse neigen, dann jede Kette im Uhrzeigersinn der Ansicht drehen.
function caHuelle(d,f,w,halb,rad,m=416,neigung=0,innen=0,wahl=false){
 if(typeof wahl!=='boolean'||(wahl&&(!Number.isInteger(m)||m<24||m>1024||d.k.length>255)))throw Error('Auflösung oder Zahl der Ketten prüfen');
 if(!(innen>=0&&innen<halb&&typeof innen==='number'))throw Error('Innenradius prüfen');
 const c0=cos(neigung),s0=sin(neigung);
 const einzeln=Array.isArray(rad);
 if(einzeln&&(rad.length!==d.k.length||rad.length<1||rad.length>32||!Array.from(rad).every(v=>Number.isFinite(v)&&v>=1&&v<=6)))throw Error('Je Datenreihe einen Stützradius zwischen 1 und 6 Å angeben');
 const k=m/(2*halb),h=m/2,r=(einzeln?max(...rad):rad)*k,q=m*m,z=new Float32Array(q).fill(-1000),typ=new Uint8Array(q);
 for(let i=0;i<d.k.length;i++){
  const r=(einzeln?rad[i]:rad)*k,r2=r*r,t=d.k[i],u=cos(w[i])*k/d.h,v=sin(w[i])*k/d.h;
  for(let j=0;j<t.length;j+=6){
   const U=parseInt(t.slice(j,j+2),16)-128,Y=parseInt(t.slice(j+2,j+4),16)-128,D=parseInt(t.slice(j+4,j+6),16)-128;
   const X=c0*U+s0*D,Z=(c0*D-s0*U)*k/d.h;
   const a=h+u*X+v*Y,b=h+v*X-u*Y;
   for(let y=max(0,floor(b-r));y<=min(m-1,b+r);y++){
    const zeile=r2-(y-b)*(y-b);if(zeile<=0)continue;
    let x0=sqrt(zeile);
    for(let x=max(0,floor(a-x0));x<=min(m-1,a+x0);x++){
     const v=zeile-(x-a)*(x-a);if(v<=0)continue;
     const index=x+m*y,p=Z+sqrt(v);
     if(z[index]<p){z[index]=p;typ[index]=i}
    }
   }
  }
 }
 // Eine optionale, konzentrische Kugel im selben Å-Maßstab verdeckt hintere Punkte.
 if(innen>0){
  const rr=innen*k,rr2=rr*rr;
  for(let y=max(0,floor(h-rr));y<=min(m-1,h+rr);y++){
   const dy=y-h,u=rr2-dy*dy;if(u<0)continue;
   const seite=sqrt(u);
   for(let x=max(0,floor(h-seite));x<=min(m-1,h+seite);x++){
    const dx=x-h,v=u-dx*dx;
    if(v>=0&&z[x+m*y]<sqrt(v))z[x+m*y]=-1000
   }
  }
 }
 // Glätten innerhalb der sichtbaren Oberfläche. Kein Mischen unterschiedlicher Kettenfarben.
 const a=new Float32Array(q);
 for(let i=0;i<2;i++){
  for(let j=m;j<q-m;j++)if(z[j]>-900){
   const c=z[j],links=z[j-1],rechts=z[j+1],oben=z[j-m],unten=z[j+m];
   a[j]=(4*c+(abs(c-links)<r?links:c)+(abs(c-rechts)<r?rechts:c)+(abs(c-oben)<r?oben:c)+(abs(c-unten)<r?unten:c))*.125
  }else a[j]=-1000;
  z.set(a)
 }
 const rgb=f.map(c=>[1,3,5].map(i=>parseInt(c.slice(i,i+2),16))),img=new Uint8ClampedArray(q*4),
 schatten=[1,-1,m,-m,m+1,m-1,1-m,-m-1].map(x=>x*max(2,round(r*.65)));
 for(let j=m*3;j<q-m*3;j++){
  const c=z[j];if(c< -900)continue;
  const X=clamp(z[j-2]-z[j+2],-12,12),Y=clamp(z[j-m*2]-z[j+m*2],-12,12),d=1/sqrt(X*X+Y*Y+16);
  const l=max(0,(-.394*X-.52*Y+3.03)*d),g=pow(max(0,(-.242*X-.309*Y+3.681)*d),27);
  let a=0;
  for(let p=0;p<schatten.length;p++){const b=z[j+schatten[p]]-c;if(b>0)a+=min(1,b/r)}
  const b=1-.075*a,licht=(.32+.78*l)*b,spiegel=b*g*86+9*(1-4*d),col=rgb[typ[j]];
  for(let i=0;i<3;i++)img[4*j+i]=licht*col[i]+spiegel;
  img[4*j+3]=255
 }
 const im=document.createElement('canvas');im.width=m;im.height=m;
 im.getContext('2d').putImageData(new ImageData(img,m,m),0,0);
 if(!wahl)return im;
 // Nur der vorderste sichtbare Bildpunkt zählt. Koordinaten relativ zum gezeichneten Quadrat.
 function treffer(u,v){
  if(!Number.isFinite(u)||!Number.isFinite(v)||u<0||u>=1||v<0||v>=1)return -1;
  const j=floor(u*m)+m*floor(v*m);
  return img[j*4+3]?typ[j]:-1
 }
 return {bild:im,treffer}
}
