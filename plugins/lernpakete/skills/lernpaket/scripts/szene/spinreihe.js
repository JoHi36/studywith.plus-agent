// Spindiagramm für eine einzelne entartete Unterschale eines freien Atoms.
// Auf einer gemeinsamen Quantisierungsachse kodieren + und − die beiden Projektionen.
// Eine absichtlich falsche Ergänzung bleibt darstellbar, ohne als Zustand zu gelten.
function spinreihe(vor,platz,spin){
 if(!Array.isArray(vor)||![1,3,5,7].includes(vor.length)||!Number.isInteger(platz)||platz<1||platz>vor.length||![-.5,.5].includes(spin))throw new RangeError('Orbital oder Spin');
 const besetzt=[];
 let summe=0,e=0,allein=0,oben=0,unten=0,pauli=true;
 for(let j=0;j<vor.length;j++){
  const z=vor[j];
  if(typeof z!=='string'||!['','+','-','+-','-+'].includes(z))throw new RangeError('Vorbelegung');
  const reihe=z+(j===platz-1?(spin>0?'+':'-'):'');
  if(reihe.length>2||reihe==='++'||reihe==='--')pauli=false;
  if(reihe.length===1){allein++;if(reihe==='+')oben++;else unten++}
  for(const s of reihe){summe+=s==='+'?.5:-.5;e++}
  besetzt.push(reihe)
 }
 const maxAllein=Math.min(e,2*vor.length-e);
 const hund=pauli&&allein===maxAllein&&(oben===0||unten===0);
 return {besetzt,pauli,hund,e,allein:pauli?allein:null,projektion:pauli?summe:null}
}
