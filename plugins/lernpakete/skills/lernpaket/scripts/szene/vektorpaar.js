// Vom gemeinsamen Scheitelpunkt aus. Das positive y zeigt nach oben.
// Die Winkelhalbierende liegt auf +y, der Winkel zwischen den Pfeilen in Grad.
function vektorpaar(links,rechts,grad){
 if(![links,rechts,grad].every(Number.isFinite)||links<0||rechts<0||links>1e12||rechts>1e12||grad<0||grad>180)throw new RangeError('Zwei Beträge und Innenwinkel');
 const w=grad*Math.PI/360,h=grad===180?0:Math.cos(w),s=Math.sin(w);
 const a={x:-links*s,y:links*h},b={x:rechts*s,y:rechts*h};
 const x=(rechts-links)*s,y=(links+rechts)*h;
 const betrag=Math.hypot(x,y);
 return {a,b,x,y,betrag,richtung:betrag===0?null:Math.atan2(x,y)*180/Math.PI}
}
// Direkter Griff an einem Schenkel. Seite beim Antippen festlegen.
// Der tote Bereich um den Scheitel meldet null und behält dadurch die vorige Wahl.
function griffAmSchenkel(dx,dy,seite,minGrad,maxGrad,toterRadius){
 if(![dx,dy,minGrad,maxGrad,toterRadius].every(Number.isFinite)||![-1,1].includes(seite)||minGrad<0||maxGrad>180||minGrad>=maxGrad||toterRadius<0)throw new RangeError('Winkelgriff');
 if(Math.hypot(dx,dy)<=toterRadius)return null;
 const w=2*Math.atan2(Math.max(0,seite*dx),Math.max(0,dy))*180/Math.PI;
 return Math.min(maxGrad,Math.max(minGrad,w))
}
// Kleiner Winkel ABC aus drei Punkten in derselben euklidischen 3D-Koordinatenbasis.
// Vor der Projektion auf die Zeichenfläche messen.
function winkelABC(a,b,c){
 for(const p of [a,b,c])if(!Array.isArray(p)||p.length!==3||![p[0],p[1],p[2]].every(x=>Number.isFinite(x)&&Math.abs(x)<=1e12))throw new RangeError('Drei Raumpunkte');
 function norm(p){
  const u=[p[0]-b[0],p[1]-b[1],p[2]-b[2]],s=Math.hypot(...u);
  if(s<1e-12)throw new RangeError('Schenkel zu kurz');
  return u.map(x=>x/s)
 }
 const u=norm(a),v=norm(c);
 const sin=Math.hypot(u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0]);
 return Math.atan2(sin,u[0]*v[0]+u[1]*v[1]+u[2]*v[2])*180/Math.PI
}
