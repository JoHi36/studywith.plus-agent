// Nur im lokalen Testrechner. Keine Paketdaten annehmen und keine Dateien öffnen.
import {createHash} from 'node:crypto'
const fordere=(test,hinweis)=>{if(!test)throw Error('Demovergleich neu ausführen. '+hinweis)}
const hash=bytes=>createHash('sha256').update(bytes).digest('hex')
const roh=(x,n)=>{
 fordere(Buffer.isBuffer(x)&&x.length>0&&x.length<=n,'Datei fehlt oder überschreitet die Schranke.')
 return hash(x)
}
function zusammen(stand){
 const {sprache,thema,breite,hoehe,farbmodus,skala,touch,umgebung}=stand
 fordere(typeof sprache==='string'&&/^[a-z]{2}(?:-[A-Z]{2})?$/.test(sprache)&&typeof thema==='string'&&/^[a-z][a-z0-9-]{0,64}$/.test(thema),'Sprache und Referenzfach angeben.')
 fordere([breite,hoehe].every(x=>Number.isSafeInteger(x)&&x>=240&&x<=4096)&&['dark','light'].includes(farbmodus)&&Number.isFinite(skala)&&skala>=.5&&skala<=4&&typeof touch==='boolean','Die Ansicht vollständig angeben.')
 const ein=Object.entries(umgebung)
 fordere(ein.length>=4&&ein.length<=512&&['player','pruefer','browser','demo'].every(k=>Object.hasOwn(umgebung,k)),'Browser, Player, Muster und Prüfwerkzeuge erfassen.')
 for(const [k,v]of ein)fordere(/^[a-zA-Z0-9][a-zA-Z0-9./_-]{0,150}$/.test(k)&&typeof v==='string'&&v.length===64&&/^[a-f0-9]{64}$/.test(v),'Umgebung mit SHA-256 kennzeichnen.')
 const kanten=ein.sort((a,b)=>a[0]<b[0]?-1:a[0]>b[0]?1:0)
 return hash(JSON.stringify([1,sprache,thema,breite,hoehe,farbmodus,skala,touch,kanten]))
}
function pruefe(stand,protokoll,bilder){
 const kontext=zusammen(stand),beleg=roh(protokoll,2*1024*1024)
 const d=JSON.parse(protokoll.toString('utf8')),fehlerfrei=a=>Array.isArray(a)&&a.length===0
 fordere(d.key==='Demo-'+stand.thema+'-1-'+stand.breite+'-'+stand.farbmodus&&d.waechter===true&&fehlerfrei(d.errors)&&d.zustand?.open===true&&d.attempt?.[0]===true&&d.laufzeit&&Object.keys(d.laufzeit).length===0,'Vollständigen, unabhängigen Durchgang mit Fehlerwache laden.')
 const reihe=['start','eingriff','offen']
 fordere(Array.isArray(d.measures)&&d.measures.length===3&&Array.isArray(bilder)&&bilder.length===3,'Drei Zustände mit Bildschirmfoto belegen.')
 const h=bilder.map((b,j)=>{
  const digest=roh(b,12*1024*1024),m=d.measures[j]
  fordere(b.length>64&&b.subarray(0,8).toString('hex')==='89504e470d0a1a0a'&&b.toString('ascii',12,16)==='IHDR'&&b.readUInt32BE(16)===Math.round(stand.breite*stand.skala)&&b.readUInt32BE(20)===Math.round(stand.hoehe*stand.skala),'PNG-Maße der Ansicht prüfen.')
  fordere(m.phase===reihe[j]&&fehlerfrei(m.snapshot?.issues)&&fehlerfrei(m.outer)&&m.styles===null,'Die Vergleichsszene hat offene Befunde.')
  if(j<2)fordere(Array.isArray(m.snapshot.fields)&&m.snapshot.fields.length>0&&m.snapshot.fields.every(x=>typeof x.kind==='string'&&x.style&&Object.keys(x.style).length>0),'Standardfelder zum Vergleichen fehlen.')
  return digest
 })
 fordere(new Set(h).size===3,'Die drei Fotos müssen unterschiedliche Zustände zeigen.')
 return {marke:hash(JSON.stringify([kontext,beleg,h])),referenz:d.measures[0].snapshot}
}
export function referenzMarke(stand,protokoll,bilder){return pruefe(stand,protokoll,bilder).marke}
export function referenzLesen(marke,stand,protokoll,bilder){
 const x=pruefe(stand,protokoll,bilder)
 fordere(marke===x.marke,'Bezugsdaten oder Vergleichsmaßstab haben sich geändert.')
 return x.referenz
}
