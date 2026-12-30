// Außen sichtbarer, nicht anwählbarer Zusammenhang im aktuellen Tiefenbild.
// Kein Zeiger durch ein anderes Objekt. Wenn eine Fläche zu klein ist, entfällt der Hinweis.
function bezugspunkt(ids,n,ziel,ausgabe,platz){
 const details=Math.max(2,Math.ceil(7*n/ausgabe)),frei=Math.ceil(platz*n/ausgabe),hoch=Math.ceil(10*n/ausgabe);
 let beste=null;
 for(const d of [1,-1]){
  const grenze=new Int16Array(n),treffer=new Int16Array(n);
  for(let y=0;y<n;y++){
   let x=n-1;
   const an=j=>ids[y*n+(d===1?j:n-1-j)];
   while(x>=0&&!an(x))x--;
   grenze[y]=x;
   if(x<0||an(x)!==ziel)continue;
   let a=x;
   while(a>=0&&an(a)===ziel)a--;
   treffer[y]=x-a
  }
  for(let y=hoch;y<n-hoch;y++){
   if(treffer[y]<details)continue;
   let maxX=grenze[y],sicher=true;
   const x=grenze[y]-Math.max(1,Math.floor(details*.42)),u=d===1?x:n-1-x;
   for(let j=y-hoch;j<=y+hoch;j++){
    maxX=Math.max(maxX,grenze[j]);
    if(Math.abs(j-y)<=Math.ceil(details*.22)&&ids[j*n+u]!==ziel)sicher=false
   }
   if(!sicher||maxX+frei>=n)continue;
   const wert=Math.min(details*5,treffer[y])-2*(maxX-grenze[y])-Math.abs(y-n*.56)*.08+(d===1?1:0);
   if(!beste||wert>beste.wert)beste={wert,u,y,d}
  }
 }
 return beste
}
function lagehilfeB(ids,n,k,m){
 const {s,x,y}=m,t=cfg.bezug[1];
 ctx.save();ctx.font='660 '+Math.max(15,13*px)+'px '+font;
 const breit=ctx.measureText(t).width+2*px;
 const mass=s*scale,abstand=Math.max(0,(breit+12*px-x)*scale);
 const p=bezugspunkt(ids,n,k,mass,abstand);
 if(p){
  const u=x+(p.u+.5)*s/n,v=y+(p.y+.5)*s/n,z=p.d>0?W-breit:breit;
  line(u,v,z-3*px*p.d,v,alpha(black,.73),3.7*px);
  line(u,v,z-3*px*p.d,v,ink,1.58*px);
  ring(u,v,2.77*px,black,1.25*px,white);
  caption(t,z,v,ink,15,p.d>0?'left':'right',660,breit)
 }
 ctx.restore()
}
