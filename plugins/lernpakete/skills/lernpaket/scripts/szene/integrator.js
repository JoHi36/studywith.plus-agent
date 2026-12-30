// Passives RC-Kompartiment. Eingaben: C in pF, konstantes G in nS, Ruhe in mV,
// Strompulse [Start in ms, Breite in ms, Strom in pA]. Keine regenerativen Ströme.
// 1 pA/nS = 1 mV. Überlappungen werden analytisch und ohne Rasterfehler summiert.
function rcantwort(C,G,ruhe,pulse){
 if(![C,G,ruhe].every(Number.isFinite)||C<.1||C>100000||G<.01||G>10000||ruhe< -200||ruhe>200||
   !Array.isArray(pulse)||pulse.length>32)throw Error('Ungültige RC-Daten');
 const tau=C/G,folge=[];
 for(const p of pulse){
  if(!Array.isArray(p)||p.length!==3||!p.every(Number.isFinite)||p[0]<0||p[1]<=0||
    p[0]+p[1]>10000||p[1]<.0001||Math.abs(p[2])>100000)throw Error('Ungültiger Strompuls');
  folge.push([p[0],p[0]+p[1],p[2]/G])
 }
 function wert(t){
  if(!Number.isFinite(t)||t<0||t>20000)throw Error('Ungültige Abtastzeit');
  let v=ruhe;
  for(const [a,b,z]of folge){
   if(t>a)v+=z*(-Math.expm1(-(Math.min(t,b)-a)/tau))*Math.exp(-Math.max(t-b,0)/tau)
  }
  return v
 }
 // Für abschnittsweise konstante Ströme liegen die Extrema an den Schaltzeitpunkten.
 const zeit=[...new Set([0,...folge.flatMap(p=>p.slice(0,2))])].sort((a,b)=>a-b);
 const knicke=zeit.map(t=>[t,wert(t)]);
 const spitze=knicke.reduce((p,k)=>p[1]>=k[1]?p:k),tal=knicke.reduce((p,k)=>p[1]<=k[1]?p:k);
 return {wert,tau,spitze,tal,knicke}
}
