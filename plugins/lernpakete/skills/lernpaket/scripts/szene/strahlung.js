// Monoenergetische Primärstrahlen. Einheiten keV, cm²/g, g/cm³ und mm.
// Bei einer Absorptionskante stehen linker und rechter Grenzwert direkt hintereinander.
function materialMu(punkte,dichte) {
 if(!Array.isArray(punkte)||punkte.length<2||punkte.length>4096||!Number.isFinite(dichte)||dichte<=0)throw new RangeError('Messreihe und Dichte prüfen');
 const daten=[];
 for(let i=0;i<punkte.length;i++){
  const p=punkte[i];
  if(!Array.isArray(p)||p.length!==2||!p.every(Number.isFinite)||!(p[0]>0&&p[1]>0&&p[1]*dichte>0&&Number.isFinite(p[1]*dichte)))throw new RangeError('Ungültiger Messpunkt');
  const [E,m]=p;
  if(i&&daten[i-1][0]>E||i>1&&daten[i-2][0]===E)throw new RangeError('Energien ordnen und Kanten prüfen');
  daten.push([E,m*dichte])
 }
 if(daten[0][0]===daten[daten.length-1][0])throw new RangeError('Zu kleiner Tabellenbereich');
 return function muBei(E,seite=''){
  if(!Number.isFinite(E)||E<daten[0][0]||E>daten[daten.length-1][0])throw new RangeError('Energie außerhalb der Tabelle');
  if(!['','links','rechts'].includes(seite))throw new RangeError('Kantenseite prüfen');
  let i=0,j=daten.length-1;
  while(i<j){
   const k=Math.floor((i+j)/2);
   if(daten[k][0]<E)i=k+1;else j=k
  }
  const [x,b]=daten[i];
  if(E===x&&i+1<daten.length&&daten[i+1][0]===E){
   if(!seite)throw new RangeError('Linken oder rechten Grenzwert wählen');
   return seite==='links'?b:daten[i+1][1]
  }
  if(seite)throw new RangeError('Keine doppelte Energie an diesem Punkt');
  if(x===E)return b;
  const [u,a]=daten[i-1];
  const r=(Math.log(E)-Math.log(u))/(Math.log(x)-Math.log(u));
  const m=Math.exp((1-r)*Math.log(a)+r*Math.log(b));
  if(!Number.isFinite(m)||m<=0)throw new RangeError('Tabellenauflösung prüfen');
  return m
 }
}
function durchlassMu(mu,mm){
 if(!Number.isFinite(mu)||mu<=0||!Number.isFinite(mm)||mm<0)throw new RangeError('Schwächungswert oder Dicke prüfen');
 const z=mu*(mm/10),halb=10*Math.LN2/mu;
 if(!Number.isFinite(z)||!Number.isFinite(halb)||!(halb>0))throw new RangeError('Einheiten prüfen');
 return {anteil:Math.exp(-z),entfernt:-Math.expm1(-z),halbwertMm:halb}
}
// Lineare Lehrskala. Der Anteil ist die Position auf der Skala vor Rundung.
function grauwertHU(zahl,mitte,breite){
 if(![zahl,mitte,breite].every(Number.isFinite)||!(breite>0))throw new RangeError('Fenster prüfen');
 const unten=mitte-breite/2,oben=mitte+breite/2;
 if(!(unten<mitte&&mitte<oben&&Number.isFinite(unten)&&Number.isFinite(oben)))throw new RangeError('Fenstergrenzen prüfen');
 const anteil=zahl<=unten?0:zahl>=oben?1:.5+(zahl-mitte)/breite;
 return {unten,oben,anteil,stufe:Math.round(255*anteil),gesaettigt:zahl<=unten||zahl>=oben}
}
