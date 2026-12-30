export const szene=()=>{
 const results={fields:[],media:[],issues:[],manual:[]}
 if(typeof globalThis.__swpSchrift==='function'){
  const s=globalThis.__swpSchrift()
  results.beschriftung=s
  results.issues.push(...s.fehler)
  results.manual.push(...s.hinweise)
 }
 const W=innerWidth, H=innerHeight
 const rect=e=>e.getBoundingClientRect()
 const visual=e=>{const r=rect(e),s=getComputedStyle(e);return r.width>0&&r.height>0&&s.display!=='none'&&s.visibility==='visible'&&Number(s.opacity)>0}
 const see=(r,i)=>{if(r.left< -1||r.top< -1||r.right>W+1||r.bottom>H+1)results.issues.push(i+' liegt außerhalb der Lernfläche')}
 const mark=(a)=>results.issues.push(a)
 const out=r=>[r.left,r.top,r.width,r.height].map(Math.round)
 const clear=c=>c==='transparent'||/rgba\([^)]*,\s*0(?:\.0+)?\s*\)$/.test(c)
 const media=[...document.querySelectorAll('canvas,svg,img,video')].filter(visual).filter(e=>rect(e).width>=W*.22&&rect(e).height>=55)
 const inspect=new Set()
 const coords=[]
 for(const m of media){
  const r=rect(m),type=m.localName
  const i=type+' '+(results.media.length+1),info={type,rect:out(r)}
  results.media.push(info)
  see(r,i)
  if(type==='img'){
   if(!m.complete||!m.naturalWidth)mark(i+' unvollständig geladen')
   continue
  }
  if(type==='video')continue
  if(type==='canvas'&&m.width&&m.height){
   try{
    const g=m.getContext('2d')
    if(g){
     const x=m.width,y=m.height
     let covered=0,total=0
     for(const u of [.035,.1,.9,.965])for(const v of [.035,.1,.9,.965]){
      if(g.getImageData(Math.floor(x*u),Math.floor(y*v),1,1).data[3]>28)covered++
      total++
     }
     info.eckpunkte=covered
     if(typeof document.createElement==='function'){
      // Nur eine lokale Stichprobe. Keine Bilddaten im Protokoll.
      const probe=document.createElement('canvas')
      probe.width=Math.min(128,x);probe.height=Math.min(128,y)
      const task=probe.getContext('2d',{willReadFrequently:true})
      task.imageSmoothingQuality='high'
      task.drawImage(m,0,0,probe.width,probe.height)
      const daten=task.getImageData(0,0,probe.width,probe.height).data
      let gemalt=0
      for(let j=3;j<daten.length;j+=4)if(daten[j]>2)gemalt++
      info.bildanteil=gemalt/(daten.length/4)
      if(!gemalt){
       if(media.length===1)mark(i+' ist vollständig durchsichtig')
       else results.manual.push(i+' leer, sichtbare Bildebenen getrennt überprüfen')
      }
     }
     if(covered>=total-1)mark(i+' ist an fast allen Randpunkten gefüllt. Bildquelle und Hintergrund prüfen')
    }else results.manual.push(i+' hat keine lesbare 2D-Oberfläche')
   }catch{results.manual.push(i+' ist ohne Pixelzugriff visuell zu kontrollieren')}
  }
  for(let n=m;n;n=n.parentElement){
   if(inspect.has(n))continue
   inspect.add(n)
   const a=getComputedStyle(n)
   const bg=!clear(a.backgroundColor)||a.backgroundImage!=='none'
   const border=['Top','Bottom','Left','Right'].some(side=>parseFloat(a['border'+side+'Width'])>0&&a['border'+side+'Style']!=='none'&&!clear(a['border'+side+'Color']))
   if(bg||border||a.boxShadow!=='none')mark(i+' hat eine zusätzliche Fläche, Schatten oder Rahmen an '+n.localName)
  }
 }
 if(!results.media.length)results.manual.push('Kein großes Bildobjekt erkennbar. Sichtprüfung nötig')
 const controls=[...document.querySelectorAll('input,button,textarea,select,[role="slider"],[role="button"],[role="radio"]')].filter(visual)
 for(const el of controls){
  const kind=el.getAttribute('role')||(el.localName==='input'?el.type:el.localName)
  const c=getComputedStyle(el),r=rect(el),name=kind+' '+(results.fields.length+1),info={kind,rect:out(r),style:{}}
  results.fields.push(info)
  for(const k of ['appearance','fontFamily','fontSize','fontWeight','borderRadius','borderTopWidth','borderTopStyle','boxShadow','letterSpacing','textTransform','accentColor','paddingBlockStart','paddingBlockEnd','minHeight'])info.style[k]=c[k]||''
  see(r,name)
  if(!el.disabled&&el.getAttribute('aria-disabled')!=='true'){
   const slider=kind==='range'||kind==='slider',cy=r.top+r.height*.5
   const rand=Math.min(20,Math.max(0,r.height*.5-1.5))
   const xs=slider?[r.left+Math.min(11,r.width*.15),r.left+r.width*.5,r.right-Math.min(11,r.width*.15)]:[r.left+r.width*.5]
   const ys=slider?[cy,cy-rand,cy+rand]:[cy]
   for(const y of ys)for(const x of xs){
    coords.push([x,y,name])
    const hit=document.elementFromPoint(x,y)
    if(!hit||!el.contains(hit))mark(name+' ist an einem Bedienpunkt verdeckt')
   }
   if((kind==='range'||kind==='slider')&&el.tabIndex<0)mark(name+' ist nicht über Tab erreichbar')
  }
  if(kind==='button'&&el.scrollWidth>el.clientWidth+1)mark(name+' mit horizontalem Überlauf')
  if(kind==='button'&&el.scrollHeight>el.clientHeight+1)mark(name+' mit vertikalem Überlauf')
 }
 if(document.documentElement.scrollWidth>W+2)mark('Horizontaler Überlauf im Widget')
 results.frame=[W,H];results.points=coords
 results.issues=[...new Set(results.issues)];results.manual=[...new Set(results.manual)]
 return results
}
export const sichtbereich=({snapshot,position})=>{
 const faults=[]
 const l=position.x,t=position.y,w=position.width,h=position.height
 const [W,H]=snapshot.frame
 if(!(W>0&&H>0&&w>0&&h>0))return ['Leere Lernfläche']
 const check=(u,v,i)=>{
  const x=l+u*w/W,y=t+v*h/H
  if(x<0||y<0||x>=innerWidth||y>=innerHeight)return faults.push(i+' außerhalb des sichtbaren Bereichs')
  const hit=document.elementFromPoint(x,y)
  if(!hit||hit.localName!=='iframe')return faults.push(i+' unter einem Element des Players')
  const b=hit.getBoundingClientRect()
  if(Math.abs(b.left-l)>1||Math.abs(b.top-t)>1||Math.abs(b.width-w)>1||Math.abs(b.height-h)>1)faults.push(i+' unter einem anderen Rahmen')
 }
 for(const [x,y,i] of snapshot.points)check(x,y,i)
 for(const obj of snapshot.media){
  const [x,y,w1,h1]=obj.rect
  for(const v of [.06,.5,.94])check(x+w1*.5,y+h1*v,obj.type)
 }
 return [...new Set(faults)]
}
export const bedienung=({reference, sample})=>{
 const diff=[]
 if(!sample.fields.length)diff.push(['Lernfläche','Keine Standardfelder gefunden. Direkte Bedienung am Objekt prüfen'])
 for(const el of sample.fields){
  const group=reference.fields.filter(x=>x.kind===el.kind)
  if(!group.length){diff.push([el.kind,'Passende Referenz fehlt']);continue}
  const deltas=group.map(x=>Object.keys(el.style).filter(k=>x.style[k]!==el.style[k]))
  const shortest=deltas.sort((x,y)=>x.length-y.length)[0]
  if(shortest.length)diff.push([el.kind,shortest])
 }
 return diff
}

export async function pruefeSzene(page,frame,reference=null){
 const origin=new URL(page.url())
 if(origin.protocol!=='file:'&&(!['http:','https:'].includes(origin.protocol)||!['127.0.0.1','localhost','[::1]'].includes(origin.hostname)))throw Error('Eine lokale Prüffassung wählen')
 if(!frame||frame.parentFrame()!==page.mainFrame())throw Error('Sichtbaren direkten Widget-Rahmen wählen')
 const elem=await frame.frameElement()
 const laeufe=[]
 // Der Player ordnet die Frage und das Modell beim ersten Laden neu an.
 // Ein Fund bei unverändertem Rahmen bleibt ein echter Fehler.
 for(let i=0;i<4;i++){
  const position=await elem.boundingBox()
  if(!position)throw Error('Widget ist nicht sichtbar')
  const snapshot=await frame.evaluate(szene)
  if(snapshot.beschriftung?.wechsel?.length){
   const b=await frame.evaluate(()=>window.__swpPruefeSchrift())
   laeufe.push({wechsel:snapshot.beschriftung.wechsel,zwischen:b.zwischen,innen:snapshot.issues})
   if(!b.wechsel.length&&i<3)continue
  }
  const outer=await page.evaluate(sichtbereich,{position,snapshot})
  const ende=await elem.boundingBox()
  if(!ende)throw Error('Widget ist nach der Messung verschwunden')
  const delta=Math.max(...['x','y','width','height'].map(k=>Math.abs(ende[k]-position[k])))
  const styles=reference?bedienung({reference,sample:snapshot}):null
  if(delta<=1)return {snapshot,outer,styles,laeufe}
  laeufe.push({position,ende,delta,outer,innen:snapshot.issues,styles})
  if(i===3)return {snapshot,outer:[...outer,'Die Lernfläche bewegt sich während der Prüfung weiter.'],styles,laeufe}
  await page.waitForTimeout(115)
 }
 throw Error('Sichtprüfung blieb unvollständig')
}

/** Nur nach „Prüfen“ im lokalen Originalplayer ausführen. Die Sollwerte bleiben außerhalb des Widgets. */
export function leseWertung(){
 return {open:plus.open,fields:plus.inputs.map(a=>({id:a.id,kind:a.kind,value:plus.value(a.id),share:plus.result(a.id)?.share??null}))}
}
/** Ein positiver Testfall mit numerischen Sollfeldern oder Beispielwerten und eigener Score-Wertung. */
export function pruefeWertung(inputs,state){
 if(!state?.open||!Array.isArray(inputs)||!inputs.length||!Array.isArray(state.fields))throw Error('Keine geöffnete Wertung')
 const key=a=>a.id,ids=inputs.map(key),observed=state.fields.map(key)
 if(ids.length!==observed.length||[ids,observed].some(a=>new Set(a).size!==a.length||!a.every(x=>typeof x==='string'&&x.trim())))throw Error('Unvollständige oder doppelte Felder')
 const scores=inputs.filter(a=>a.kind==='score')
 let graded=0,examples=0
 for(const a of inputs){
  const b=state.fields.find(v=>v.id===a.id)
  if(!b||a.kind!==b.kind)throw Error('Feld fehlt oder hat andere Art')
  if(a.kind==='score'){
   if(b.share!==1)throw Error('Score nicht vollständig erreicht')
   graded++
   continue
  }
  if(a.kind!=='number'||!Number.isFinite(b.value))throw Error('Eigener Bedienversuch erforderlich')
  if(Number.isFinite(a.expected)){
   if(Math.abs(b.value-a.expected)>1e-6||b.share!==1)throw Error('Numerisches Ziel verfehlt')
   graded++
   continue
  }
  if(!Number.isFinite(a.example)||!scores.length||b.share!==null||Math.abs(b.value-a.example)>1e-6)throw Error('Beispiel oder getrennte Wertung prüfen')
  examples++
 }
 if(!graded)throw Error('Kein Ergebnis ausgewertet')
 return {graded,examples}
}

/** Vor der Navigation aktivieren und nach jedem Schritt abfragen. Keine Stacktraces, URLs oder Dialoginhalte übernehmen. */
export function szenenwache(page){
 const probleme=new Map()
 const fehler=e=>{
  const name=String(e?.name||'Error').replace(/[^a-zA-Z0-9_]/g,'').slice(0,40)||'Error'
  const k=probleme.has(name)||probleme.size<8?name:'Weitere'
  probleme.set(k,(probleme.get(k)||0)+1)
 }
 page.on('pageerror',fehler)
 let zu=false
 function pruefe(schritt,auswertung){
  if(zu)throw Error('Szenenwache ist bereits beendet')
  const fund=Array.from(probleme,([name,n])=>name+' × '+n)
  if(auswertung){
   const {snapshot,outer,styles}=auswertung
   if(!snapshot||!Array.isArray(snapshot.issues)||!Array.isArray(outer))throw Error('Szenenmessung unvollständig')
   if(snapshot.issues.length)fund.push(...snapshot.issues)
   if(outer.length)fund.push(...outer)
   if(styles?.length)fund.push('Bedienelemente weichen von der Demo ab')
  }
  if(fund.length)throw Error(schritt+' · '+fund.join(' / ').slice(0,340))
 }
 function ende(){
  if(zu)return
  page.off('pageerror',fehler)
  zu=true
 }
 return {pruefe,ende,zaehlung:()=>Object.fromEntries(probleme)}
}
