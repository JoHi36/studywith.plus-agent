// Gerichtete Verbindungen. Keine Aussage über Volumen, Konzentration, Druck oder Richtung realer Diffusion.
// Kante [von,nach,Schaltstelle] mit Knoten ab 0. Schaltstelle 0 bleibt offen.
function durchgang(n,kanten,start,sperre=0,zumZiel=false){
 const zahl=(x,lo,hi)=>Number.isInteger(x)&&x>=lo&&x<=hi;
 const liste=(x,max)=>Array.isArray(x)&&x.length>0&&x.length<=max&&Object.keys(x).length===x.length;
 if(!zahl(n,2,64)||!liste(kanten,192)||!liste(start,n)||!zahl(sperre,0,64)||typeof zumZiel!=='boolean')throw Error('Ungültige Angaben zum Weg');
 const nach=Array.from({length:n},()=>[]),gesehen=Array(n).fill(false),schritte=[],ids=new Set();
 let bekannt=sperre===0;
 for(const k of kanten){
  if(!Array.isArray(k)||k.length!==3)throw Error('Dreiergruppe für Verbindung erwartet');
  const [a,b,t]=k;
  if(!zahl(a,0,n-1)||!zahl(b,0,n-1)||!zahl(t,0,64)||a===b||ids.has(a*64+b))throw Error('Ungültige oder doppelte Verbindung');
  ids.add(a*64+b);
  if(t>0&&t===sperre){bekannt=true;continue}
  nach[zumZiel?b:a].push(zumZiel?a:b)
 }
 if(!bekannt)throw Error('Unbekannte Schaltstelle');
 for(const k of start){
  if(!zahl(k,0,n-1)||gesehen[k])throw Error('Ungültiger oder doppelter Startpunkt');
  gesehen[k]=true;schritte.push(k)
 }
 for(let i=0;i<schritte.length;i++){
  for(const z of nach[schritte[i]])if(!gesehen[z]){gesehen[z]=true;schritte.push(z)}
 }
 return gesehen
}
