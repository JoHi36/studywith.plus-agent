// Messreihen mit ungleichen Abständen. Die erste Spalte enthält die streng
// aufsteigende physikalische Koordinate. Die Nummer der Probe beginnt bei 1.
function messfolge(quelle){
 if(!Array.isArray(quelle)||quelle.length<2||quelle.length>4096)throw new RangeError('Umfang der Messreihe');
 const daten=[];
 for(let i=0;i<quelle.length;i++){
  const z=quelle[i];
  if(!Array.isArray(z)||z.length<2||z.length>8||i&&z.length!==daten[0].length)throw new RangeError('Messspalten');
  const kopie=[];
  for(let k=0;k<z.length;k++){
   if(!Number.isFinite(z[k]))throw new RangeError('Messwert');
   kopie.push(z[k])
  }
  if(i&&kopie[0]<=daten[i-1][0])throw new RangeError('Reihenfolge der Messpunkte');
  daten.push(kopie)
 }
 const grenze=(i,l=1,r=daten.length)=>{
  if(!Number.isInteger(i)||i<l||i>r)throw new RangeError('Messpunkt außerhalb des Fensters');
  return i
 };
 function wert(i){return daten[grenze(i)-1].slice()}
 function fenster(von=1,bis=daten.length){
  grenze(von);grenze(bis,von+1);
  const x0=daten[von-1][0],x1=daten[bis-1][0],d=x1-x0;
  if(!Number.isFinite(d)||d<=0)throw new RangeError('Spannweite');
  const ort=i=>(daten[grenze(i,von,bis)-1][0]-x0)/d;
  for(let j=von+1;j<=bis;j++)if(ort(j)<=ort(j-1))throw new RangeError('Achsenauflösung');
  function naechste(u){
   if(!Number.isFinite(u))throw new RangeError('Zeigerposition');
   if(u<=0)return von;
   if(u>=1)return bis;
   let a=von,b=bis;
   while(b-a>1){
    const c=Math.floor((a+b)/2);
    if(ort(c)<=u)a=c;else b=c
   }
   return u-ort(a)<=ort(b)-u?a:b
  }
  // Beim Streichen über die Messwertzeile wird nach Probennummer fein justiert.
  function schieben(i,weg,abstand){
   grenze(i,von,bis);
   if(!Number.isFinite(weg)||!Number.isFinite(abstand)||abstand<=0)throw new RangeError('Verschiebung');
   const n=Math.sign(weg)*Math.floor(Math.abs(weg)/abstand+.5);
   return Math.min(bis,Math.max(von,i+n))
  }
  return {von,bis,x0,x1,ort,naechste,schieben}
 }
 return {anzahl:daten.length,wert,fenster}
}
