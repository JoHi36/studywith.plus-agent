function insist(ok,msg){if(!ok)throw Error(msg)}
function unpack(o){
 if(o.jsonrpc){
  insist(o.result&&!o.result.isError,'Serverfehler')
  return JSON.parse(o.result.content[0].text)
 }
 return o
}
function ids(items,name){
 const out=items.map(x=>x.id)
 insist(out.every(x=>typeof x==='string'&&x.length>0)&&new Set(out).size===out.length,name+'-IDs prüfen')
 return out
}
function tree(nodes,depth=1){
 insist(depth<=2,'Nur Kapitel und eine Ebene von Unterkapiteln zulässig')
 insist(Array.isArray(nodes)&&nodes.length,'Leere oder ungültige Kapitelliste')
 return nodes.flatMap(n=>{
  insist(n&&typeof n==='object'&&Object.keys(n).every(k=>['id','title','fragments','sections'].includes(k)),'Ungültige Kapitelstruktur')
  insist([n.id,n.title].every(v=>typeof v==='string'&&v.trim())&&!n.title.includes('::'),'Kapitel-ID oder Titel ungültig')
  insist(Array.isArray(n.fragments)&&n.fragments.every(v=>typeof v==='string'),n.id+' braucht eine Liste fragments, ggf. []')
  return 'sections' in n?[n,...tree(n.sections,depth+1)]:[n]
 })
}
function stable(o){
 if(Array.isArray(o))return o.map(stable)
 if(o&&typeof o==='object')return Object.fromEntries(Object.keys(o).sort().map(k=>[k,stable(o[k])]))
 return o
}
function equal(a,b){return JSON.stringify(stable(a))===JSON.stringify(stable(b))}
function validate(p){
 insist(p.format==='plus'&&p.version===2&&p.id&&p.title,'Erwartet .plus v2 mit Titel und ID')
 const tasks=p.fragments, keys=ids(tasks,'Aufgaben'),chapters='sections' in p?tree(p.sections):[]
 ids(chapters,'Kapitel')
 insist(tasks.length>0&&(!chapters.length||equal([...keys].sort(),chapters.flatMap(x=>x.fragments||[]).sort())),'Kapitelzuordnung prüfen')
 let assets=p.assets||[],images=new Set(ids(assets,'Medien')),apps=0
 for(const a of assets){
  insist(typeof a.data==='string'&&a.data.length>0&&a.data.length%4===0&&/^[A-Za-z0-9+/]*={0,2}$/.test(a.data),'Bilddaten prüfen '+a.id)
  if(a.type.startsWith('image/'))insist(a.alt&&a.credit,'Alternativtext und Nachweis fehlen '+a.id)
 }
 for(const f of tasks){
  function checkMedia(o){
   if(!o||typeof o!=='object')return
   if(typeof o.asset==='string')insist(images.has(o.asset),'Fehlendes Bild '+o.asset+' in '+f.id)
   if(o.shell==='app'&&o.assets)for(const v of Object.values(o.assets)){
    if(typeof v==='string')insist(images.has(v),'Fehlendes Modellbild in '+f.id)
    else insist(typeof v?.medium==='string'&&v.medium.length>0,'Medienverweis prüfen '+f.id)
   }
   for(const v of Object.values(o))checkMedia(v)
  }
  checkMedia(f)
  if(f.shell!=='app')continue
  apps++
  const levels=[f,...(f.stufen||[])]
  insist(levels.length===3&&new Set(levels.map(x=>x.question)).size===3,'Drei Stufen fehlen '+f.id)
  for(const t of levels){
   insist(t.shell==='app'&&t.question&&t.app&&t.inputs?.length&&t.solution&&!t.ladder,'Unvollständige Mini-App '+f.id)
   ids(t.inputs,'Eingabe '+f.id)
   for(const a of t.inputs){
    if(a.expected===undefined)continue
    if(a.kind==='number'){
     insist(a.min<=a.expected&&a.expected<=a.max&&a.expected!==a.start,'Bereich oder Startwert prüfen '+f.id)
     if(a.step!==undefined){
      let n=(a.expected-a.min)/a.step
      insist(a.step>0&&Math.abs(n-Math.round(n))<1e-6,'Schrittweite prüfen '+f.id)
     }
    }
    if(['choice','choices'].includes(a.kind))insist([a.expected].flat().every(v=>a.options.includes(v)),'Auswahl prüfen '+f.id)
   }
  }
 }
 return {titel:p.title,aufgaben:tasks.length,fachkapitel:p.sections?.length||1,miniApps:apps,medien:assets.length}
}
function verify(p,u,r,list){
 const q=r.paket
 validate(p);validate(q)
 insist(u.hochgeladen&&u.packageId&&u.packageId===r.packageId,'Paket-ID oder Bestätigung fehlt')
 insist(u.versionId&&u.versionId===r.versionId,'Abweichende Version')
 insist(u.fragmente===p.fragments.length,'Abweichende Anzahl')
 const copy=JSON.parse(JSON.stringify(p))
 const aliases=new Map(),used=new Set()
 for(const a of copy.assets||[]){
  const b=q.assets.find(x=>!used.has(x.id)&&x.data===a.data&&x.type===a.type&&x.alt===a.alt&&x.credit===a.credit)
  insist(b,'Medienabweichung '+a.id)
  aliases.set(a.id,b.id);used.add(b.id);a.id=b.id
 }
 function fix(x){
  if(!x||typeof x!=='object')return
  if(aliases.has(x.asset))x.asset=aliases.get(x.asset)
  if(x.shell==='app'&&x.assets)for(const [k,v] of Object.entries(x.assets))if(typeof v==='string'&&aliases.has(v))x.assets[k]=aliases.get(v)
  for(const y of Object.values(x))fix(y)
 }
 fix(copy.fragments)
 const sort=a=>[...(a||[])].sort((x,y)=>x.id<y.id?-1:x.id>y.id?1:0)
 // Die Kapitel legen die Lernreihenfolge fest. Der Server liefert die Aufgaben in dieser Reihenfolge.
 // Die Zuordnung ist oben vollständig geprüft. Kapitel und deren Reihenfolge müssen unverändert sein.
 const ordered=o=>o.sections?.length?sort(o.fragments):o.fragments
 const left={...copy,assets:sort(copy.assets),fragments:ordered(copy)},right={...q,assets:sort(q.assets),fragments:ordered(q)}
 insist(equal(left,right),'Abweichung in '+[...new Set([...Object.keys(left),...Object.keys(right)])].filter(k=>!equal(left[k],right[k])).join(', '))
 return {packageId:u.packageId,versionId:u.versionId,rueckvergleich:true,gleicheKapitelreihenfolge:equal(p.sections,q.sections),abweichendeSpeicherreihenfolge:!equal(p.fragments.map(x=>x.id),q.fragments.map(x=>x.id)),oeffentlichGelistet:list.packages.some(x=>x.packageId===u.packageId)}
}
function stock(p,u,r,list,mine){
 const result=verify(p,u,r,list);
 insist(Array.isArray(mine.pakete),'Frische Antwort von list_packages erforderlich')
 const same=mine.pakete.filter(x=>x.packageId===u.packageId)
 insist(same.length===1,'Eigene Paket-ID fehlt oder ist nicht eindeutig')
 const m=same[0]
 insist(m.versionId===u.versionId&&m.titel===p.title&&m.karten===p.fragments.length,'Abweichung zwischen Konto und Rücklesung')
 const hits=list.packages.filter(x=>x.packageId===u.packageId)
 const entries=hits.length===1&&hits[0].title===p.title&&hits[0].cardCount===p.fragments.length
 const current=entries&&hits[0].versionId===u.versionId
 return {...result,imKonto:true,titelbild:!!m.titelbild,beschreibung:!!m.beschreibung?.trim(),
  weitereGleichnamige:mine.pakete.filter(x=>x.titel===m.titel&&x.packageId!==m.packageId).length,
  eintragPasst:!!entries,oeffentlicheVersion:current?'bestätigt':entries&&!(hits[0].versionId)?'keine Versionsangabe':hits.length?'prüfen':'nicht gelistet',
  hinweis:'Der Kontonachweis belegt keine Sichtprüfung einer bereits geöffneten mobilen Liste.'}
}
function embed(template,p){
 const marker='id="paket">null</script>'
 insist(template.split(marker).length===2,'Player-Vorlage prüfen')
 const raw=JSON.stringify(p).replaceAll('<','\\u003c')
 return template.replace(marker,()=>'id="paket">'+raw+'</script>')
}
function inspectScene(code,inputs=[]){
 const warnings=new Set()
 const add=s=>warnings.add(s)
 const markup=code.replace(/<script\b[^>]*>[\s\S]*?<\/script\s*>/gi,'')
 if(/<\s*(button|input|textarea|select)\b|(?:createElement|make|elem|node|h)\s*\(\s*["'](?:button|select|input|textarea)["']/i.test(code))add('Eigenes Formular oder eigene Antwortknöpfe im Widget')
 if(/#[0-9a-f]{3,8}\b|\b(?:rgba?|hsla?|oklch|oklab|lab|lch)\(|font-family\s*:/i.test(code))add('Feste Farbe im Widget. Farben und Materialschattierung aus den Designtokens ableiten')
 const blocks=[...code.matchAll(/([^{}<>]{1,140})\s*\{([^{}]{1,1100})\}/g)]
 for(const [,sel,css] of blocks){
  if(!/input::-(?:webkit-slider|moz-range)-thumb/.test(sel)&&/(?:^|[\s,>])(?:button|select|input)\b/i.test(sel)&&/(border-radius|background|hyphens|font-family)\s*:/.test(css))add('Abweichender Stil eines Standardfelds')
  if(/(?:^|[\s,])(?:body|main|canvas|svg|:root|[.#](?:board|panel|stage|card|box|canvas|display|buehne|answers))\b/i.test(sel)&&/(?:border-radius\s*:|background(?:-color)?\s*:\s*(?!\s*(?:transparent|none))\S)/i.test(css))add('Zusätzliche Fläche oder Rahmen')
 }
 if(!/<(?:svg|canvas|img|video|audio)\b/.test(markup)&&!/(?:THREE|createElement\s*\(|plus\.asset|plus\.read|createElementNS|<svg|<canvas)/.test(code))add('Kein beobachtbares Modell erkennbar')
 if(!/plus\.on\s*\(/.test(code)||!/(plus\.(?:set|control)\s*\()/.test(code))add('Eingriff oder Zustandsbindung fehlt')
 if(inputs.some(k=>k.kind==='number')&&!/plus\.control\s*\(/.test(code))add('Keine native Steuerung für die Messgröße')
 if(!/plus\.value\s*\(/.test(code)&&!/plus\.inputs/.test(code))add('Antwortzustand ohne Bezug zur Lernfläche')
 return [...warnings]
}
function decodeSVG(value){
 const chars='ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/'
 let buf=0,bits=0,s=''
 for(const ch of value){
  if(ch==='=')break
  let c=chars.indexOf(ch)
  if(c<0)continue
  buf=(buf<<6)|c;bits+=6
  if(bits>=8){bits-=8;s+=String.fromCharCode((buf>>>bits)&255);buf&=(1<<bits)-1}
 }
 return s
}
function fullBackground(svg){
 const attr=(s,k)=>s.match(new RegExp('\\b'+k+'\\s*=\\s*["\\x27]([^"\\x27]+)["\\x27]','i'))?.[1]
 const header=svg.match(/<svg\b[^>]*>/i)?.[0]||''
 const [,,width,height]=(attr(header,'viewBox')||'').trim().split(/[\s,]+/).map(Number)
 for(const [tag] of svg.matchAll(/<rect\b[^>]*>/gi)){
  if(['none','transparent'].includes(attr(tag,'fill'))||attr(tag,'opacity')==='0')continue
  if(Number.parseFloat(attr(tag,'x')||'0')!==0||Number.parseFloat(attr(tag,'y')||'0')!==0)continue
  const covers=(name,extent)=>{const a=attr(tag,name)||'';return parseFloat(a)>=(a.includes('%')?100:extent)*.975}
  if(covers('width',width)&&covers('height',height))return true
 }
 return false
}
function inspectNative(p){
 const hits=[]
 for(const m of p.assets||[]){
  if(m.type==='image/svg+xml'&&fullBackground(decodeSVG(m.data||'')))hits.push([m.id,'Gezeichnete Vollfläche hinter der Grafik'])
 }
 for(const f of p.fragments){
  const stages=[f,...(f.stufen||[])]
  if(!stages.some(a=>a.shell==='app'))continue
  if(stages.length!==3||stages.some(a=>a.shell!=='app'))hits.push([f.id,'Drei vollständige, eigenständige Mini-App-Stufen nötig'])
  const tasks=new Set()
  stages.forEach((g,n)=>{
   const key=f.id+' / '+(n+1)
   if(g.shell!=='app')return
   for(const issue of inspectScene(g.app||'',g.inputs||[]))hits.push([key,issue])
   const words=g.question?.toLowerCase().replace(/\d+(?:[.,]\d+)?/g,'…').trim()
   if(!words||tasks.has(words))hits.push([key,'Stufen ohne eigenen Denkauftrag'])
   tasks.add(words)
   for(const x of g.inputs||[]){
    if(x.kind==='number'){
     const v=x.expected??x.example, tol=x.tolerance||0
     if(!Number.isFinite(v)||v<x.min||v>x.max||!(x.step>0))hits.push([key,'Zielwert oder Schritt prüfen'])
     if(Math.abs(x.start-v)<=tol)hits.push([key,'Startwert im Lösungsbereich'])
    }
   }
  })
 }
 return hits
}

import {readFileSync,writeFileSync} from 'node:fs'
const [mode,file,...args]=process.argv.slice(2)
const read=f=>readFileSync(f,'utf8'),load=f=>unpack(JSON.parse(read(f)))
insist(file&&({lokal:0,gestaltung:0,vergleich:3,bestand:4,player:2})[mode]===args.length,'Aufruf siehe SKILL.md')
const p=load(file),out=validate(p)
if(mode==='gestaltung'){
 out.auffaelligkeiten=inspectNative(p)
 if(out.auffaelligkeiten.length)process.exitCode=1
}
if(mode==='vergleich')Object.assign(out,verify(p,...args.map(load)))
if(mode==='bestand')Object.assign(out,stock(p,...args.map(load)))
if(mode==='player'){
 const html=embed(read(args[0]),p)
 writeFileSync(args[1],html,{flag:'wx'})
 insist(read(args[1])===html,'Lesefehler')
}
console.log(JSON.stringify(out,null,2))
