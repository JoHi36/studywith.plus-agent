// Reelle Fourierkoeffizienten einer gleichmäßig abgetasteten, endlichen Periode.
// Die Werte bleiben lokal. Keine Aufnahme, Wiedergabe oder Dateizugriffe.
function wellenanteile(werte,hertz,grenze){
 const n=Array.isArray(werte)?werte.length:0;
 if(n<4||n>2048||!Number.isFinite(hertz)||hertz<1e-6||hertz>1e9||
    !Number.isInteger(grenze)||grenze<0||grenze>128||2*grenze>n)throw new RangeError('Zeitfenster oder Grenzfrequenz prüfen');
 const daten=[];
 for(let i=0;i<n;i++){
  const w=werte[i];
  if(!Number.isFinite(w)||Math.abs(w)>1e12)throw new RangeError('Lückenlose Messreihe erforderlich');
  daten.push(w)
 }
 const grund=hertz/n,anteile=[];
 for(let k=0;k<=grenze;k++){
  const rand=k===0||2*k===n;
  let a=0,b=0;
  for(let i=0;i<n;i++){
   const winkel=2*Math.PI*((k*i)%n)/n;
   a+=daten[i]*Math.cos(winkel);
   if(!rand)b+=daten[i]*Math.sin(winkel)
  }
  a*=rand?1/n:2/n;b*=2/n;
  anteile.push({k,hz:k*grund,a,b,amplitude:Math.hypot(a,b)})
 }
 function summe(bis){
  if(!Number.isInteger(bis)||bis<0||bis>grenze)throw new RangeError('Frequenzindex außerhalb des Fensters');
  const spur=new Array(n).fill(anteile[0].a);
  let quadrat=0;
  for(let k=1;k<=bis;k++){
   const {a,b}=anteile[k];
   for(let i=0;i<n;i++){
    const winkel=2*Math.PI*((k*i)%n)/n;
    spur[i]+=a*Math.cos(winkel)+b*Math.sin(winkel)
   }
  }
  for(let i=0;i<n;i++)quadrat+=(daten[i]-spur[i])**2;
  return {spur,rms:Math.sqrt(quadrat/n),minimum:Math.min(...spur),maximum:Math.max(...spur)}
 }
 return {n,dauer:n/hertz,abstand:grund,anteile:anteile.map(t=>({...t})),summe}
}
