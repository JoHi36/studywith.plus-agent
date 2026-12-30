// Vergleich eingefrorener Objektpuffer aus derselben Kamera. Kein Ausführen fremden Paketcodes.
// Vor dem Mischen von Farben, Schatten, Beschriftungen und Kantenglättung messen.
const check=(v,m)=>{if(!v)throw new Error(m)}
export function sichtanteil({breite,hoehe,szene,einzeln,kennung}){
  const n=breite*hoehe
  check([breite,hoehe].every(x=>Number.isSafeInteger(x)&&x>0)&&Number.isSafeInteger(n*4),'Ungültige Bildgröße')
  check(Number.isInteger(kennung)&&kennung>0&&kennung<256,'Objektnummer muss zwischen 1 und 255 liegen')
  for(const a of [szene,einzeln])check((a instanceof Uint8Array||a instanceof Uint8ClampedArray)&&a.length===4*n,'RGBA-Bytepuffer der angegebenen Größe erwartet')
  let isoliert=0,sichtbar=0,rand=0,randGesamt=0
  for(let i=0;i<4*n;i+=4){
    const v=szene[i],u=einzeln[i],j=i/4
    if(szene[i+1]||szene[i+2]||einzeln[i+1]||einzeln[i+2]||szene[i+3]!== (v?255:0)||einzeln[i+3]!== (u?255:0))throw Error('Objektpuffer mit Rotkanal-Kennung und transparentem Hintergrund erforderlich')
    if(u!==0&&u!==1)throw Error('Die Einzeldarstellung muss genau die Kennung 1 verwenden')
    if(v===kennung&&!u)throw Error('Maske und Szene passen nicht zur gleichen Projektion')
    const aussen=j<breite||j>=n-breite||j%breite===0||j%breite===breite-1
    if(u)isoliert++
    if(v===kennung)sichtbar++
    if(aussen&&v)randGesamt++
    if(aussen&&u)rand++
  }
  check(isoliert>0,'Zielobjekt außerhalb des Bildes oder ohne projizierte Fläche')
  return {isoliert,sichtbar,verdeckt:isoliert-sichtbar,anteil:sichtbar/isoliert,bild:sichtbar/n,rand,randGesamt}
}
// Vergleiche gleich viele vorab festgelegte Zustände in jeder Ansicht.
// Entscheidungshilfe. Die Blickrichtung muss auch anatomisch und für die Lernhandlung sinnvoll sein.
export function vergleicheAnsichten(varianten){
  check(Array.isArray(varianten)&&varianten.length>0,'Keine geprüften Perspektiven')
  const namen=new Set()
  let schluessel
  const liste=varianten.map(({name,proben})=>{
    check(typeof name==='string'&&name.trim()&&!namen.has(name),'Kameraname fehlt oder ist doppelt')
    namen.add(name)
    check(Array.isArray(proben)&&proben.length>0,'Messreihe fehlt')
    const IDs=proben.map(v=>v.fall).sort()
    check(IDs.every(x=>typeof x==='string'&&x.trim())&&new Set(IDs).size===IDs.length,'Jede Probe braucht einen eindeutigen Namen')
    schluessel??=JSON.stringify(IDs)
    check(schluessel===JSON.stringify(IDs),'Vergleich braucht dieselben Objekte und Zustände')
    for(const {anteil,bild} of proben)check([anteil,bild].every(x=>Number.isFinite(x)&&x>=0&&x<=1)&&bild<=anteil,'Ungültige Sichtwerte')
    const punkte=proben.map(p=>p.anteil*p.bild)
    return {name,schwaechste:Math.min(...punkte),mittel:punkte.reduce((a,b)=>a+b)/punkte.length,randfaelle:proben.filter(p=>p.rand>0).map(p=>p.fall)}
  })
  return liste.sort((a,b)=>b.schwaechste-a.schwaechste||b.mittel-a.mittel)
}
