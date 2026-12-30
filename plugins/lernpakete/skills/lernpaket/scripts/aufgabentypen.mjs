/**
 * Kompilierbare Standardmuster für .plus v2. Nur native Aufgaben.
 * Rückgaben sind einzelne Stufen. Ziel, Fall und Lösung bleiben bei den Autoren.
 * Keine DOM-Elemente, eigenen Klickflächen, Netzwerkaufrufe oder Schreibbefehle.
 */
const check=(x,msg)=>{if(!x)throw Error(msg)}
const label=s=>typeof s==='string'&&s.trim().length
const nat=(x)=>Number.isSafeInteger(x)&&x>=0
const unique=a=>new Set(a.map(t=>t.trim().toLocaleLowerCase('de-DE'))).size===a.length
const close=(a,b)=>Math.abs(a-b)<1e-8
function base(question,solution,asset){
 check(label(question)&&label(solution),'Auftrag und Lösung mit Rechenweg bzw. Begründung fehlen')
 check(asset==null||label(asset),'Fehlerhafte Medienkennung')
 return {question,solution,...(asset?{material:[{show:'image',asset}]}:{})}
}
export function messwert({question,solution,asset,number,unit,tolerance=0,scale}){
 check(Number.isFinite(number)&&Number.isFinite(tolerance)&&tolerance>=0,'Erwarteter Wert oder absolute Toleranz fehlt')
 const r={...base(question,solution,asset),shell:'enter',expected:{number,tolerance}}
 if(unit){check(label(unit),'Einheit leer');r.unit=unit}
 if(scale){
  const {min,max,step}=scale
  check([min,max,step].every(Number.isFinite)&&max>min&&step>0,'Skala ungültig')
  const count=(max-min)/step
  check(nat(Math.round(count))&&close(count,Math.round(count)),'Letzter Schritt unvollständig')
  const index=(number-min)/step
  check(number>=min&&number<=max&&close(index,Math.round(index)),'Messwert ist kein Skalenpunkt')
  check(Math.max(number-min,max-number)>tolerance,'Jeder Wert würde als richtig zählen')
  r.scale={min,max,step}
 }
 return r
}
export function zuordnen({question,terms,asset}){
 check(label(question)&&Array.isArray(terms)&&terms.length>=2,'Zwei unabhängige Zuordnungen erforderlich')
 for(const t of terms)check(label(t.left)&&label(t.right)&&label(t.why),'Ein Begriff oder eine Rückmeldung fehlt')
 check(unique(terms.map(t=>t.left))&&unique(terms.map(t=>t.right)),'Zuordnung nicht eindeutig')
 return {shell:'order',form:'pairs',question,pairs:terms.map(({left,right,why})=>({left,right,why})),...(asset?{material:[{show:'image',asset}]}:{})}
}
export function gegenprobe({question,groups}){
 check(label(question)&&Array.isArray(groups)&&groups.length>=2,'Eindeutige Prüfbedingung und mindestens zwei Gruppen nötig')
 for(const g of groups)check(label(g.name)&&Array.isArray(g.items)&&g.items.length&&g.items.every(label),'Leere Kategorie oder fehlender Befund')
 check(unique(groups.map(g=>g.name))&&unique(groups.flatMap(g=>g.items)),'Kategorien und Befunde müssen eindeutig sein')
 return {shell:'order',form:'groups',blind:true,question,groups:groups.map(({name,items})=>({name,items:[...items]}))}
}
export function dreistufig(meta,stufen){
 check(label(meta.id)&&label(meta.title)&&label(meta.statement)&&label(meta.explanation),'Gemeinsame Fachdaten fehlen')
 check(Array.isArray(stufen)&&stufen.length===3&&stufen.every(a=>label(a.question))&&unique(stufen.map(a=>a.question)),'Drei unterschiedliche Aufgaben erforderlich')
 check(!['ladder','stufen','steps','shell','question','formula'].some(k=>k in meta),'In die Metadaten gehören nur gemeinsame Angaben')
 const keys=['id','title','statement','explanation','extra','references','image','context','steps','stufen','ladder','formula']
 for(const stage of stufen){
  check(['select','order','enter','reveal','app'].includes(stage.shell),'Native Form fehlt oder wird hier nicht unterstützt')
  check(keys.every(k=>!(k in stage)),'Gemeinsame Angaben gehören an die Wurzel')
 }
 if(stufen.some(s=>s.point)){
  check(meta.image?.at==='task'&&label(meta.image?.asset),'Ein gemeinsames Aufgabenbild für alle Bildmarken angeben')
  check(stufen.every(s=>s.shell==='select'&&s.point===true&&Array.isArray(s.targets)&&s.targets.length>0),'Freie Marken nicht mit anderen Formen mischen. Die Abdeckungen können Details im gemeinsamen Bild verbergen.')
 }
 if(stufen.some(s=>s.shell==='app'))check(stufen.every(s=>s.shell==='app'&&label(s.app)&&s.inputs?.length&&label(s.solution)),'Drei vollständige, auswertbare Modellstufen nötig')
 return {...meta,...stufen[0],stufen:stufen.slice(1)}
}

function mitte(given,count,required){
 if(!given?.length)return {}
 check(Array.isArray(given)&&given.every(i=>nat(i)&&i<count)&&new Set(given).size===given.length&&given.length<=count-required,'Zu viele oder falsche Vorgaben')
 return {given:[...given].sort((a,b)=>a-b)}
}
export function kurve({question,x,y,values,given}){
 function achse(a){
  check(a&&label(a.label)&&Number.isFinite(a.from)&&Number.isFinite(a.to)&&a.from<a.to,'Achsenangaben prüfen')
  check(a.unit==null||label(a.unit),'Einheit fehlt')
  return {label:a.label,from:a.from,to:a.to,...(a.unit?{unit:a.unit}:{})}
 }
 const east=achse(x),north=achse(y)
 check(label(question)&&Array.isArray(values)&&values.length>=5&&values.length<=25,'Fünf bis 25 gleichmäßig verteilte Werte nötig')
 check(values.every(v=>Number.isFinite(v)&&v>=north.from&&v<=north.to),'Messung außerhalb der Achsen')
 check(4*(Math.max(...values)-Math.min(...values))>=north.to-north.from,'Verlauf nutzt weniger als ein Viertel der y-Achse')
 return {shell:'enter',question,course:{x:east,y:north,values:[...values]},...mitte(given,values.length,2)}
}
export function befundmatrix({question,columns,rows,one=true,given}){
 check(label(question)&&Array.isArray(columns)&&columns.length>=2&&columns.every(label)&&unique(columns),'Spalten prüfen')
 check(Array.isArray(rows)&&rows.length>=2&&rows.every(r=>label(r.why)&&((label(r.text)&&r.asset===undefined)||(label(r.asset)&&r.text===undefined)))&&unique(rows.map(t=>t.text?'text:'+t.text.trim():'asset:'+t.asset.trim())),'Jeder Befund braucht genau einen Text oder ein Medium und eine eigene Begründung')
 for(const r of rows){
  check(Array.isArray(r.marks)&&r.marks.length>0&&(!one||r.marks.length===1)&&r.marks.every(i=>nat(i)&&i<columns.length)&&new Set(r.marks).size===r.marks.length,'Ungültige Spaltenwahl')
 }
 return {shell:'select',question,matrix:{columns:[...columns],rows:rows.map(({text,asset,marks,why})=>({...(text?{text}:{asset}),marks:[...marks],why})),...(one?{one:true}:{})},...mitte(given,rows.length,1)}
}

/** Ein Fall mit mehreren möglichen Aussagen. Nur vollständige Auswahl ist korrekt. */
export function entscheidung({question,options,asset}){
 check(label(question)&&Array.isArray(options)&&options.length>=2,'Prüfauftrag und mindestens zwei Möglichkeiten nötig')
 for(const o of options)check(label(o.text)&&label(o.why)&&(o.correct===undefined||typeof o.correct==='boolean'),'Text, Begründung oder Wertung der Option fehlt')
 check(unique(options.map(o=>o.text)),'Gleichlautende Möglichkeiten')
 const correct=options.filter(o=>o.correct).length
 check(correct>0&&correct<options.length,'Mindestens eine richtige und eine falsche Option erforderlich')
 check(asset==null||label(asset),'Fehlerhafte Medienkennung')
 return {shell:'select',question,options:options.map(({text,why,correct})=>({text,why,...(correct?{correct:true}:{})})),...(correct>1?{multiple:true}:{}),...(asset?{material:[{show:'image',asset}]}:{})}
}
/** Ein kurzes, erfundenes Gespräch als natives Textmaterial mit anschließender Bewertungsaufgabe. */
export function gespraech({turns,task}){
 check(Array.isArray(turns)&&turns.length>=2,'Mindestens zwei Redebeiträge erforderlich')
 for(const u of turns)check(label(u.speaker)&&label(u.text),'Stimme oder Wortlaut fehlt')
 check(new Set(turns.map(t=>t.speaker.trim().toLocaleLowerCase('de-DE'))).size>=2,'Gespräch mit mehreren Personen erforderlich')
 check(task&&['enter','order','select'].includes(task.shell)&&label(task.question)&&!task.material,'Eine selbstständige native Frage ohne weiteres Material erforderlich')
 check(!['id','stufen','statement','explanation','context','references','image','ladder','app'].some(k=>k in task),'Gemeinsame Fachdaten gehören an die Wurzel')
 const text=turns.map(({speaker,text})=>speaker.trim()+' „'+text.trim()+'“').join('\n')
 return {...task,material:[{show:'text',text}]}
}

/** Zwei sichtbare Ziele und pro Karte eine Begründung. Die erste native Spalte liegt rechts. */
export function wischprobe({question,left,right,cards}){
 check(Array.isArray(cards)&&cards.length>=2,'Mindestens zwei Karten erforderlich')
 check(cards.every(r=>r.side==='left'||r.side==='right')&&new Set(cards.map(t=>t.side)).size===2,'Beide Seiten müssen vorkommen und eindeutig sein')
 return befundmatrix({question,columns:[right,left],rows:cards.map(({text,asset,side,why})=>({text,asset,marks:[side==='left'?1:0],why})),one:true})
}

/** Zwei Längen in demselben unverzerrten Bild. Pixelangaben bleiben im Arbeitsnachweis. */
export function bildmessung({question,solution,asset,unit,bild,linie,objekt,laenge,rundung,tolerance=0}){
 check(label(asset)&&label(unit),'Bild und Einheit angeben')
 check(Array.isArray(bild)&&bild.length===2&&bild.every(n=>nat(n)&&n>0),'Bildmaße in Pixeln erforderlich')
 check(Number.isFinite(laenge)&&laenge>0&&Number.isFinite(rundung)&&rundung>0,'Reale Länge und Rundung angeben')
 const strecke=seg=>{
  check(Array.isArray(seg)&&seg.length===2&&seg.every(p=>Array.isArray(p)&&p.length===2&&p.every((v,i)=>Number.isFinite(v)&&v>=0&&v<bild[i])),'Zwei Bildpunkte innerhalb des Ausschnitts erforderlich')
  const s=Math.hypot(seg[1][0]-seg[0][0],seg[1][1]-seg[0][1])
  check(s>0,'Messstrecke ist leer')
  return s
 }
 const raw=strecke(objekt)/strecke(linie)*laenge
 const number=Number((Math.round(raw/rundung)*rundung).toPrecision(13))
 check(number>0&&Number.isFinite(number)&&tolerance<number,'Einheit, Toleranz oder Auflösung überprüfen')
 return messwert({question,solution,asset,number,unit,tolerance})
}

/** Zeitpunkte derselben Phase, ganze Abtastschritte. Die Zahl der Intervalle ist um eins kleiner.
 * Unregelmäßige Intervalle bleiben erhalten. Die mittlere Frequenz ist Ereignisabstandszahl / Gesamtzeit.
 */
export function taktmessung({question,solution,asset,marken,abtastrate,ziel,rundung,tolerance=0,scale}){
 check(label(asset),'Ein auswertbares Signal als Bild angeben')
 check(Array.isArray(marken)&&marken.length>=2&&marken.every((k,i)=>nat(k)&&(i===0||marken[i-1]<k)),'Zeitmarken müssen streng steigen und ganze Abtastpositionen sein')
 check(Number.isFinite(abtastrate)&&abtastrate>0&&Number.isFinite(rundung)&&rundung>0,'Abtastfrequenz und Rundung müssen positiv sein')
 const sekunden=(marken.at(-1)-marken[0])/abtastrate
 const T=sekunden/(marken.length-1)
 const einheiten=new Map([['periode',[T,'s']],['dauer',[1000*T,'ms']],['frequenz',[1/T,'Hz']],['proMinute',[60/T,'/min']],['kreisfrequenz',[2*Math.PI/T,'rad/s']]])
 check(einheiten.has(ziel),'Zielgröße der Messung prüfen')
 const [wert,unit]=einheiten.get(ziel)
 const number=Number((Math.round(wert/rundung)*rundung).toPrecision(13))
 check(Number.isFinite(number)&&number>0&&tolerance<number,'Einheit, Toleranz oder Auflösung überprüfen')
 return messwert({question,solution,asset,unit,number,tolerance,scale})
}

/** Allgemeiner Vergleich mehrerer geschlossener Messbereiche mit einer Punktmessung.
 *  Bereichsgrenzen gehören zum Intervall. Namen und Begründungen ergeben sich aus der Fachquelle.
 *  Die Lernfläche entscheidet über die Auswahl. Keine eigene Benutzeroberfläche.
 */
export function intervallvergleich({question,asset,wert,bereiche,antworten}){
 check(Number.isFinite(wert)&&label(asset),'Messwert oder Kennung der beschrifteten Abbildung fehlt')
 check(Array.isArray(bereiche)&&bereiche.length>=2&&bereiche.length<=4,'Zwei bis vier vergleichbare Bereiche angeben')
 for(const v of bereiche)check(label(v.name)&&Number.isFinite(v.von)&&Number.isFinite(v.bis)&&v.von<v.bis,'Ungültiger Bereich')
 const namen=bereiche.map(v=>v.name)
 check(unique(namen),'Bezeichnungen nicht eindeutig')
 const normal=l=>l.slice().sort().join('\u0000')
 const korrekt=normal(bereiche.filter(v=>v.von<=wert&&wert<=v.bis).map(v=>v.name))
 check(Array.isArray(antworten)&&antworten.length>=2,'Vergleichsmöglichkeiten fehlen')
 const angeboten=new Set()
 const options=antworten.map(a=>{
    const liste=a.enthalten
    check(Array.isArray(liste)&&liste.every(s=>namen.includes(s))&&unique(liste),'Unbekannte oder doppelte Bereichskennung')
    const schluessel=normal(liste)
    check(!angeboten.has(schluessel),'Zwei Antworten meinen dieselbe Auswahl')
    angeboten.add(schluessel)
    return {text:a.text,why:a.why,correct:schluessel===korrekt}
 })
 check(angeboten.has(korrekt),'Richtige Kombination fehlt')
 return entscheidung({question,asset,options})
}

/** Feste Reihenfolge, die ganze Zeile ist antippbar. Nur der erste Fehler zählt.
 * Spätere Zeilen müssen ihre Herleitung mit dem korrigierten Wert erhalten.
 * Fachliche Richtigkeit und Abhängigkeit der Zeilen separat prüfen.
 */
export function fehlerkette({question,schritte,asset,zeilenbild=false}){
 check(Array.isArray(schritte)&&schritte.length>=2&&schritte.length<=5,'Zwei bis fünf Zeilen erforderlich')
 check(schritte.every(s=>s&&label(s.text)&&label(s.why)&&['stimmt','ursache','folge'].includes(s.befund)),'Zeile, Befund oder Begründung fehlt')
 const i=schritte.findIndex(s=>s.befund==='ursache')
 check(i>=0&&schritte.every((s,j)=>s.befund===(j<i?'stimmt':j===i?'ursache':'folge')),'Genau ein Ausgangsfehler und danach nur abhängige Schritte')
 const normal=t=>t.trim().replace(/\s+/gu,' ').toLocaleLowerCase('de-DE')
 check(unique(schritte.map(s=>normal(s.text))),'Gleiche Zeile mehrfach')
 const options=schritte.map(({text,why,ersatz},j)=>{
  check(j<i?ersatz===undefined:label(ersatz)&&normal(ersatz)!==normal(text),'Jede betroffene Zeile braucht ihre Korrektur')
  const rueckgabe=j<i?'Bis hier stimmt die Rechnung. ':j===i?'Erster Fehler. Richtig ist „'+ersatz.trim()+'“. ':'Folgefehler. Richtig ist „'+ersatz.trim()+'“. '
  return {text:'Fehler in Zeile '+(j+1),correct:i===j,why:rueckgabe+why.trim()}
 })
 const aufgabe=entscheidung({question,options,asset})
 check(typeof zeilenbild==='boolean'&&(!zeilenbild||label(asset)),'Zeilenbild erfordert ein vorhandenes Material mit allen Schritten')
 const text=schritte.map(({text},j)=>'('+String(j+1)+') '+text.trim()).join(' · ')
 return {...aufgabe,material:zeilenbild?aufgabe.material:[...(aufgabe.material||[]),{show:'text',text}],fixedOrder:true}
}

/** Polygonzug aus Messwerten. Vorzeichen beziehen sich auf die angegebene Nulllinie.
 * Außerhalb des Messbereichs wird nie extrapoliert. Bei Nulldurchgängen getrennte Integrale.
 * Die Karte nutzt nur die native Zahleneingabe. Rohwerte und Prüfparameter bleiben beim Autor. */
export function kurvenbilanz({question,solution,asset,unit,punkte,fenster,basis=0,ziel='netto',faktor=1,start=0,rundung,tolerance=0,scale}){
 check(label(unit)&&label(asset),'Kurve als Medium und Einheit angeben')
 check(Array.isArray(punkte)&&punkte.length>=2&&punkte.every((p,i)=>Array.isArray(p)&&p.length===2&&Number.isFinite(p[0])&&Number.isFinite(p[1])&&(!i||p[0]>punkte[i-1][0]))&&Object.keys(punkte).length===punkte.length,'Wertepaare mit streng zunehmender erster Koordinate erforderlich')
 check(Number.isFinite(basis)&&Number.isFinite(faktor)&&faktor>0&&Number.isFinite(start)&&Number.isFinite(rundung)&&rundung>0,'Nulllinie, Umrechnung, Anfangsgröße und Auflösung prüfen')
 check(fenster===undefined||Array.isArray(fenster)&&fenster.length===2,'Intervall angeben')
 const [a,b]=fenster===undefined?[punkte[0][0],punkte.at(-1)[0]]:fenster
 check(Number.isFinite(a)&&Number.isFinite(b)&&a<b&&a>=punkte[0][0]&&b<=punkte.at(-1)[0],'Das Intervall muss im Messbereich liegen')
 check(['netto','positiv','negativ','betrag','mittel'].includes(ziel),'Unbekannte Kurvengröße')
 check(start===0||ziel==='netto','Anfangsgröße nur für eine Nettobilanz')
 let pos=0,neg=0
 for(let i=1;i<punkte.length;i++){
  const [x0,y0]=punkte[i-1],[x1,y1]=punkte[i],links=Math.max(a,x0),rechts=Math.min(b,x1)
  if(links>=rechts)continue
  const y=x=>y0+(y1-y0)*((x-x0)/(x1-x0))-basis
  const u=y(links),v=y(rechts),d=rechts-links
  check([u,v,d,x1-x0].every(Number.isFinite),'Ungültiges Teilintervall')
  if(u>=0&&v>=0)pos+=d*(u+v)/2
  else if(u<=0&&v<=0)neg+=d*(u+v)/2
  else{
   const plus=Math.max(u,v),minus=Math.min(u,v)
   pos+=d*(plus/(plus-minus))*plus/2
   neg+=d*(-minus/(plus-minus))*minus/2
  }
 }
 const wert=({netto:pos+neg,positiv:pos,negativ:neg,betrag:pos-neg,mittel:(pos+neg)/(b-a)})[ziel]*faktor+start
 const z=Math.abs(wert)/rundung
 check(Number.isFinite(z)&&z<=Number.MAX_SAFE_INTEGER&&Number.isFinite(pos-neg),'Größenordnung oder Auflösung unzulässig')
 const round=Math.sign(wert)*Math.floor(z+.5+Math.min(1e-10,Number.EPSILON*z*4))
 const number=Number((round*rundung).toPrecision(14))||0
 check(Number.isFinite(round*rundung)&&Number.isFinite(number)&&Math.abs(number-wert)<=.500001*rundung,'Auflösung reicht für diese Daten nicht aus')
 check(tolerance<rundung,'Toleranz würde benachbarte Rundungswerte akzeptieren')
 return messwert({question,solution,asset,unit,number,tolerance,scale})
}

/** Zwei Koordinaten einer stückweise linearen Messkurve vergleichen.
 * Die Ausgabe ist eine native Zahlenaufgabe. Punkte, Intervall und Rundungsregel bleiben beim Autor.
 */
export function sekantenwert({question,solution,asset,unit,punkte,fenster,ziel='steigung',faktor=1,rundung,tolerance=0,scale}){
 check(label(unit)&&label(asset),'Kurvenmedium und Zieleinheit angeben')
 check(Array.isArray(punkte)&&punkte.length>=2&&punkte.length<=1000000&&Object.keys(punkte).length===punkte.length,'Zwei bis eine Million Messpunkte erforderlich')
 let vorher=-Infinity
 for(const paar of punkte){
  check(Array.isArray(paar)&&paar.length===2&&Number.isFinite(paar[0])&&Number.isFinite(paar[1])&&paar[0]>vorher,'Messpunkte ohne Lücken oder Wiederholungen in aufsteigender Reihenfolge angeben')
  vorher=paar[0]
 }
 check(Array.isArray(fenster)&&fenster.length===2,'Ableseintervall fehlt')
 const [a,b]=fenster
 check(Number.isFinite(a)&&Number.isFinite(b)&&a<b&&a>=punkte[0][0]&&b<=punkte.at(-1)[0]&&Number.isFinite(b-a),'Ableseintervall außerhalb der Kurve oder leer')
 check(Number.isFinite(faktor)&&faktor>0&&Number.isFinite(rundung)&&rundung>0,'Einheitenfaktor und Auflösung müssen positiv sein')
 check(Number.isFinite(tolerance)&&tolerance>=0&&tolerance<rundung,'Unzulässige Toleranz')
 check(['steigung','differenz','kehrwert','prozent'].includes(ziel),'Unbekannte Aufgabe')
 function y(x){
  let l=0,r=punkte.length-1
  while(r>l+1){
   const m=Math.floor((l+r)/2)
   if(punkte[m][0]<=x)l=m
   else r=m
  }
  const [x0,y0]=punkte[l],[x1,y1]=punkte[r]
  if(x===x0)return y0
  if(x===x1)return y1
  check(Number.isFinite(x1-x0)&&Number.isFinite(y1-y0),'Interpolation nicht möglich')
  return y0+(y1-y0)*((x-x0)/(x1-x0))
 }
 const anfang=y(a),ende=y(b),delta=ende-anfang
 check([anfang,ende,delta].every(Number.isFinite),'Ungültige Änderung')
 if(ziel==='kehrwert')check(delta!==0,'Kehrwert waagerechter Sekante ist nicht definiert')
 if(ziel==='prozent')check(anfang>0&&faktor===1,'Prozentänderung verlangt einen positiven Ausgangswert und unveränderte Einheiten')
 const roh=(ziel==='steigung'?delta/(b-a):ziel==='differenz'?delta:ziel==='kehrwert'?(b-a)/delta:100*delta/anfang)*faktor
 const z=Math.abs(roh)/rundung
 check(Number.isFinite(z)&&z<=Number.MAX_SAFE_INTEGER&&(!(delta&&roh===0)),'Präzision für diese Größenordnung unzureichend')
 const gerundet=Math.sign(roh)*Math.floor(z+.5+Math.min(1e-10,Number.EPSILON*z*4))
 const number=Number((gerundet*rundung).toPrecision(14))||0
 check(Number.isFinite(gerundet*rundung)&&Number.isFinite(number)&&Math.abs(number-roh)<=.500001*rundung,'Auflösung ist zu fein')
 return messwert({question,solution,asset,number,unit,tolerance,scale})
}


// Aus derselben Geometrie werden die Zeichnung und das native Zahlenfeld abgeleitet.
// Koordinaten in einem gemeinsamen Bildsystem. Oben links ist der Ursprung.
// abstand enthält die relativen Längen pro Bildpunkt in x- und y-Richtung.
export function bildwinkel({question,solution,asset,bild,achse,strecke,punkt,ziel='winkel',abstand=[1,1],rundung,tolerance=0,scale}){
 const paar=p=>Array.isArray(p)&&p.length===2&&Number.isFinite(p[0])&&Number.isFinite(p[1])
 check(label(asset)&&paar(bild)&&bild.every(d=>nat(d)&&d>1),'Bild und Maße angeben')
 check(paar(abstand)&&abstand.every(d=>d>0),'Die Bildkalibrierung muss in beiden Richtungen positiv sein')
 check(['horizontal','winkel','anteil'].includes(ziel),'Unbekannte Bildmessung')
 const max=ziel==='anteil'?100:90
 check(Number.isFinite(rundung)&&rundung>0&&rundung<=max&&Number.isFinite(tolerance)&&tolerance>=0&&tolerance<max/2,'Auflösung und Ablesetoleranz prüfen')
 const innen=p=>paar(p)&&p.every((v,i)=>v>=0&&v<bild[i])
 const dist=(a,b)=>a.map((v,i)=>(b[i]-v)*abstand[i])
 function vektor(s){
  check(Array.isArray(s)&&s.length===2&&innen(s[0])&&innen(s[1]),'Beide Marken müssen im Bild liegen')
  const v=dist(s[0],s[1]),l=Math.hypot(...v)
  check(Number.isFinite(l)&&l>0,'Unmessbare Strecke')
  return [v[0]/l,v[1]/l,l]
 }
 const [x,y,l]=vektor(achse)
 let roh
 if(ziel==='anteil'){
  check(innen(punkt)&&strecke===undefined,'Nur einen Projektionspunkt angeben')
  const [dx,dy]=dist(achse[0],punkt)
  const f=(dx*x+dy*y)/l
  check(Number.isFinite(f)&&f>=-1e-12&&f<=1+1e-12,'Projektion außerhalb der Referenzstrecke')
  roh=100*Math.max(0,Math.min(1,f))
 }else{
  check(punkt===undefined&&(ziel!=='horizontal'||strecke===undefined),'Unzutreffende Marken für diese Messung')
  const [u,v]=ziel==='horizontal'?[1,0]:vektor(strecke)
  roh=Math.atan2(Math.abs(x*v-y*u),Math.abs(x*u+y*v))*180/Math.PI
 }
 const z=roh/rundung
 check(Number.isFinite(z)&&z<=1e12,'Auflösung ist zu fein')
 const number=Number((Math.floor(z+.5+Math.min(1e-9,Number.EPSILON*z*8))*rundung).toPrecision(13))||0
 check(number>=0&&number<=max&&Math.abs(number-roh)<=.500001*rundung,'Unbrauchbare Rundung')
 if(scale)check(scale.min>=0&&scale.max<=max,'Skala für den kleineren Winkel oder Anteil prüfen')
 return messwert({question,solution,asset,number,unit:ziel==='anteil'?'%':'°',tolerance,scale})
}


// Daten einer Stufe für das freie Antippen, ohne zweite Oberfläche. Bild am Fragment setzen.
export function bildmarken({question,bild,marken,breite=264}){
 check(label(question)&&Array.isArray(bild)&&bild.length===2&&nat(bild[0])&&bild[0]>1&&nat(bild[1])&&bild[1]>1,'Frage und Bildgröße fehlen')
 check(Number.isFinite(breite)&&breite>0&&breite<=320,'Anzeigebreite des Bildes auf einem schmalen Telefon angeben')
 check(Array.isArray(marken)&&marken.length>0&&Object.keys(marken).length===marken.length,'Markierungen ohne Lücken angeben')
 const [W,H]=bild,targets=[],pct=n=>+n.toFixed(5)
 for(const m of marken){
  check(m&&label(m.name)&&label(m.why)&&Array.isArray(m.mitte)&&m.mitte.length===2&&Array.isArray(m.groesse)&&m.groesse.length===2,'Name, Begründung, Mittelpunkt und Ausdehnung erforderlich')
  const [x,y]=m.mitte,[w,h]=m.groesse
  check([x,y,w,h].every(Number.isFinite)&&Math.min(w,h)*breite/W>=44,'Tippfläche auf dem kleinen Display zu klein')
  const l=x-w/2,t=y-h/2
  check(l>=0&&t>=0&&l+w<=W&&t+h<=H,'Markierung muss vollständig im Bild liegen')
  const z={name:m.name.trim(),why:m.why.trim(),x:pct(100*l/W),y:pct(100*t/H),w:pct(100*w/W),h:pct(100*h/H)}
  for(const a of targets)check(a.x+a.w<=z.x+1e-6||z.x+z.w<=a.x+1e-6||a.y+a.h<=z.y+1e-6||z.y+z.h<=a.y+1e-6,'Die Trefferflächen überschneiden sich')
  targets.push(z)
 }
 check(unique(targets.map(t=>t.name)),'Jede Stelle eindeutig benennen')
 return {question,shell:'select',point:true,targets}
}
