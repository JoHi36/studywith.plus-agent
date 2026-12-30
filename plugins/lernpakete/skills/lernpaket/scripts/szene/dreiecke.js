// Modellteile als relative Koordinaten, Normalen und Dreiecke, ohne Netzaufruf.
function renderMesh(mesh,size,params,shade,ids){
 let W=size,H=size;
 const img=new Uint8ClampedArray(4*W*H),depth=new Float32Array(W*H).fill(-10);
 function tri(a,b,c,nummer){
let x0=max(0,Math.ceil(min(a[0],b[0],c[0]))),x1=min(W-1,Math.floor(max(a[0],b[0],c[0]))),y0=max(0,Math.ceil(min(a[1],b[1],c[1]))),y1=min(H-1,Math.floor(max(a[1],b[1],c[1])));
if(x1<x0||y1<y0)return;
let bx=b[0]-a[0],by=b[1]-a[1],cx=c[0]-a[0],cy=c[1]-a[1],det=bx*cy-cx*by;
if(abs(det)<1e-6)return;
for(let y=y0;y<=y1;y++)for(let x=x0;x<=x1;x++){
let i=(cy*(x-a[0])-cx*(y-a[1]))/det,j=(bx*(y-a[1])-by*(x-a[0]))/det,k=1-i-j;
if(i<-.00001||j<-.00001||k<-.00001)continue;
let z=a[2]*k+b[2]*i+c[2]*j,n=y*W+x;
if(depth[n]>=z)continue;
depth[n]=z;if(ids)ids[n]=nummer;let o=n*4;
for(let l=0;l<3;l++)img[o+l]=a[l+3]*k+b[l+3]*i+c[l+3]*j;
if(params.fasern[nummer-1]){
 const u=a[6]*k+b[6]*i+c[6]*j,v=a[7]*k+b[7]*i+c[7]*j;
 const z=1+.09*sin(u+.92*sin(v*.43))+.056*sin(2.21*u+v*.78)+.04*sin(3.63*u+.24*v);
 img[o]=img[o]*z;img[o+1]=img[o+1]*z;img[o+2]=img[o+2]*z
}
img[o+3]=255;
}}

 const {az=0,tilt=0,roll=0,gain=.92,shift=[0,0]}=params;
 const ca=cos(az),sa=sin(az),ct=cos(tilt),st=sin(tilt),cr=cos(roll),sr=sin(roll);
 const rot=(x,y,z)=>{let a=ca*x+sa*z,b=ca*z-sa*x,d=ct*y-st*b;return [a*cr-d*sr,d*cr+a*sr,ct*b+st*y]};
 mesh.forEach(([v,n,f],i)=>{
  let p=[];
  const h=params.fasern[i];
  const [a,b,c]=h||[0,0,1],w=hypot(a,b,c),r=hypot(a,b)||w;
  const u=hypot(a,b)?[b/r,-a/r,0]:[1,0,0],uy=hypot(a,b)?[a*c/r/w,b*c/r/w,-r/w]:[0,1,0];
  function v0(j,richtung){return (v[j]*richtung[0]+v[j+1]*richtung[1]+v[j+2]*richtung[2])*.021}
  for(let j=0;j<v.length;j+=3){
   let [x,y,z]=rot(v[j]/30000,v[j+1]/30000,v[j+2]/30000);
   const xyz=rot(n[j]/124,n[j+1]/124,n[j+2]/124);
   let rgb=shade(i,xyz,x,y,z,j/3);
   p.push([W*(.5+shift[0]+x*gain),H*(.5+shift[1]+y*gain),z,...rgb,h?v0(j,u):0,h?v0(j,uy):0])
  }
  for(let j=0;j<f.length;j+=3)tri(p[f[j]],p[f[j+1]],p[f[j+2]],i+1);
 })
 if(params.ausschnitt){
  for(let j=0;j<H;j++)for(let i=0;i<W;i++){
   const k=i+j*W,n=ids[k];
   if(!n)continue;
   const a=2*i/W-1,b=2*j/H-1;
   let t=clamp((1-sqrt(a*a+b*b))*(params.wahl[n-1]?12:3.34));
   img[4*k+3]=255*t*t*(3-2*t);
   if(t<.42)ids[k]=0
  }
 }
 const im=document.createElement('canvas');im.width=size;im.height=size;
 im.getContext('2d').putImageData(new ImageData(img,W,H),0,0);return im
}
function castShades(cols){
 const rgba=c=>[1,3,5].map(i=>parseInt(c.slice(i,i+2),16));
 let table=cols.map(group=>group.map(rgba));
 return (i,n,x,y,z)=>{
  let [nx,ny,nz]=n;if(nz<0){nx=-nx;ny=-ny;nz=-nz}
  const [sh,md,hi,glint]=table[i];
  let d=clamp(.17-.59*nx-.67*ny+.38*nz),r=clamp(.98-nz);
  let fill=clamp((.55+.45*x+.13*z)*max(0,.63*nx+.29*ny+.25*nz));
  let spot=pow(clamp(-.307*nx-.36*ny+.88*nz),27);
  let rim=pow(r,2.1)*.45,scale=.77+clamp(.26+.7*z-.5*y)*.31;
  return sh.map((v,k)=>{
   const a=lerp(sh[k],md[k],clamp(2*d+.44*fill));
   const b=lerp(a,hi[k],clamp(1.69*(d-.45)+.18*fill));
   return lerp(b*scale,glint[k],clamp(.52*spot+rim+.08*fill))
  })
 }
}
