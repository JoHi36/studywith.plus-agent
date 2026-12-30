// In der Auflösung den Weg vom Start der Kette zur erfragten Position verfolgen.
function folgeA(ort,ende){
 const get=i=>ort.punkte[gruppenA[i-1].atom],frei=i=>{
  const p=get(i);
  if(hitA(ort,p.x,p.y)!==i||p.r<8*px)return false;
  return gruppenA.every((a,j)=>j===i-1||hypot(p.x-get(j+1).x,p.y-get(j+1).y)>21*px)
 };
 const farbe=gutA();
 for(let i=1;i<=ende;i++){
  if(!frei(i))continue;
  const p=get(i);
  if(i<ende&&frei(i+1)){
   const q=get(i+1),d=hypot(q.x-p.x,q.y-p.y);
   if(d>22*px)line(lerp(p.x,q.x,9*px/d),lerp(p.y,q.y,9*px/d),lerp(q.x,p.x,9*px/d),lerp(q.y,p.y,9*px/d),farbe,2*px)
  }
  ring(p.x,p.y,9*px,i===ende?farbe:white,1.3*px,alpha(black,.85));
  caption(String(i),p.x,p.y,white,13*px,'center',700,17*px)
 }
}
