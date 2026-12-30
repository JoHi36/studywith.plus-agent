// Verteilungsdiagramm bei vorgegebenem pH. Makroskopische, stufenweise Abgabe von H⁺.
function saeureAnteile(pH,stufen){
 if(!Number.isFinite(pH)||pH< -2||pH>16||!Array.isArray(stufen)||stufen.length<1||stufen.length>6)
  throw new RangeError('pH oder Zahl der Stufen außerhalb des Modells');
 const z=[0];
 for(let i=0;i<stufen.length;i++){
  const k=stufen[i];
  if(!Number.isFinite(k)||k< -5||k>20||(i>0&&k<stufen[i-1]))
   throw new RangeError('Aufsteigende makroskopische pKa-Werte angeben');
  z.push(z[i]+pH-k)
 }
 const spitze=Math.max(...z),r=z.map(w=>Math.pow(10,w-spitze));
 const sum=r.reduce((a,b)=>a+b,0),anteil=r.map(a=>a/sum);
 const abgegeben=anteil.reduce((a,v,i)=>a+i*v,0);
 return {anteil,abgegeben}
}
