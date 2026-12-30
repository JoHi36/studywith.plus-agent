/* Nur per Playwright addInitScript in der lokalen, netzisolierten Prüfung einsetzen.
   Die Originalaufrufe und die Zeichenfläche bleiben unverändert. Kein Code fürs Paket. */
(() => {
 if (typeof CanvasRenderingContext2D==='undefined'||window.__swpSchrift) return
 // Passive Startdiagnose. Es werden nur Zähler für das aktuelle Fenster geführt.
 // Ein Hinweis auf eine fehlende Initialisierung ändert nie die Entscheidung der Prüfung.
 const parentpage=window.top===window
 let daten=0,felder=0,zustaende=0,hoehe=0
 const start=new WeakMap()
 addEventListener('message',e=>{
   const typ=e.data?.plus
   if(!parentpage){
     if(e.source!==window.parent)return
     if(typ==='load'){daten++;felder=Array.isArray(e.data.fields)?e.data.fields.length:0}
     if(typ==='state')zustaende++
   }else if(typ==='ready'&&e.source){
     const f=[...document.querySelectorAll('iframe')].find(a=>a.contentWindow===e.source)
     if(f)start.set(f,(start.get(f)||0)+1)
   }else if(typ==='height')hoehe++
 },{capture:true})
 Object.defineProperty(window,'__swpStart',{value:()=>parentpage?
   {bereit:[...document.querySelectorAll('iframe')].map(f=>start.get(f)||0),hoehe}:
   {daten,felder,zustaende}})
 const proto=CanvasRenderingContext2D.prototype
 const tafel=new WeakMap()
 const id=e=>tafel.get(e)
 const punkt=(m,x,y)=>[m.a*x+m.c*y+m.e,m.b*x+m.d*y+m.f]
 const kasten=(m,l,t,r,b)=>{
   const q=[punkt(m,l,t),punkt(m,r,b),punkt(m,l,b),punkt(m,r,t)]
   const xs=q.map(a=>a[0]),ys=q.map(a=>a[1])
   return [Math.min(...xs),Math.min(...ys),Math.max(...xs),Math.max(...ys)]
 }
 const beobachten=(name,fn)=>{
   const original=proto[name]
   if(!original)return
   proto[name]=function(...args){
     const result=Reflect.apply(original,this,args)
     try{if(this.canvas?.isConnected)fn(this,args)}catch{tafel.set(this.canvas,{texte:[],unsicher:true})}
     return result
   }
 }
 beobachten('reset',ctx=>tafel.delete(ctx.canvas))
 beobachten('clearRect',(ctx,[x,y,w,h])=>{
   const e=ctx.canvas,b=id(e)
   if(!b)return
   const m=ctx.getTransform()
   const [l,t,r,u]=kasten(m,x,y,x+w,y+h)
   if(!m.b&&!m.c&&l<.01&&t<.01&&r>=e.width-.01&&u>=e.height-.01)tafel.delete(e)
   else {b.texte=b.texte.filter(z=>z.a[0]<l||z.a[1]<t||z.a[2]>r||z.a[3]>u);b.unsicher=true}
 })
 function messen(ctx,[s,x,y,maxBreite]){
   if(!ctx.globalAlpha||maxBreite<=0||s==null||!String(s).trim()||!Number.isFinite(x+y))return
   const e=ctx.canvas
   let b=id(e)
   if(!b||b.w!==e.width||b.h!==e.height){b={texte:[],w:e.width,h:e.height};tafel.set(e,b)}
   if(b.texte.length>=320){b.unsicher=true;return}
   const m=ctx.getTransform(),z=ctx.measureText(s)
   const f=maxBreite&&z.width?Math.min(1,maxBreite/z.width):1
   const l=x-z.actualBoundingBoxLeft*f,r=x+z.actualBoundingBoxRight*f
   const t=y-z.actualBoundingBoxAscent,u=y+z.actualBoundingBoxDescent
   const a=kasten(m,l,t,r,u)
   if(!a.every(Number.isFinite)){b.unsicher=true;return}
   b.texte.push({s:String(s).slice(0,72),a,f,schraeg:!!(m.b||m.c)})
 }
 beobachten('fillText',messen)
 beobachten('strokeText',messen)
 Object.defineProperty(window,'__swpSchrift',{value:()=>{
   const fehler=[],hinweise=[],wechsel=[]
   let anzahl=0,tafeln=0
   for(const e of document.querySelectorAll('canvas')){
     const b=id(e),r=e.getBoundingClientRect()
     if(!b||!r.width||!r.height||!e.width||!e.height||getComputedStyle(e).visibility==='hidden')continue
     // Der Browser hat das vorige Pixelbild beim Setzen von width/height gelöscht.
     // Dessen alte Schriftkoordinaten dürfen nicht gegen die neue Höhe geprüft werden.
     if(b.w!==e.width||b.h!==e.height){
       wechsel.push({vor:[b.w,b.h],nach:[e.width,e.height]})
       fehler.push('Nach Größenänderung fehlt die neue Zeichnung')
       continue
     }
     const sx=r.width/e.width,sy=r.height/e.height,alt=[]
     tafeln++
     if(b.unsicher)hinweise.push('Unvollständige Messung, Zeichenfläche visuell prüfen')
     for(const z of b.texte){
       const [x,y,a,c]=z.a,w=a-x,h=c-y
       if(w<=0||h<=0)continue
       if(z.f<.84&&z.s.length>=3)hinweise.push('„'+z.s+'“ auf '+Math.round(z.f*100)+' % der normalen Breite gestaucht')
       const rand=[-x*sx,-y*sy,(a-e.width)*sx,(c-e.height)*sy]
       const u=Math.max(...rand)
       if(u>1)(b.unsicher||z.schraeg?hinweise:fehler).push('„'+z.s+'“ '+['links','oben','rechts','unten'][rand.indexOf(u)]+' um '+u.toFixed(1)+' px außerhalb der Zeichenfläche')
       for(const q of alt){
         const [i,j,l,m]=q.a
         if(z.schraeg||q.schraeg)continue
         const deckung=Math.max(0,Math.min(a,l)-Math.max(x,i))*Math.max(0,Math.min(c,m)-Math.max(y,j))
         const dx=Math.max(i-a,x-l)*sx,dy=Math.max(j-c,y-m)*sy
         // Nebeneinanderstehende Zahlen können optisch zu einer falschen Zahl verschmelzen.
         // Auch winzige negative Abstände, gleiche Werte und gemischte Einheiten erkennen.
         const zahlen=/^\s*[+−-]?(?:\d|[.,]\d)/u
         const zeile=Math.abs(y+c-j-m)<=.55*Math.min(h,m-j)
         if(zeile&&dx>=-3&&dx<5&&zahlen.test(q.s)&&zahlen.test(z.s)){
           hinweise.push('Zahlenabstand unter 5 px zwischen „'+q.s+'“ und „'+z.s+'“')
           continue
         }
         if(z.s===q.s)continue
         if((dx>=0&&dx<2&&dy< -3)||(dy>=0&&dy<2&&dx< -5))hinweise.push('Unter 2 px Abstand zwischen „'+q.s+'“ und „'+z.s+'“')
         if(deckung>.25*Math.min(w*h,(l-i)*(m-j)))hinweise.push('Mögliche Überlagerung von „'+q.s+'“ und „'+z.s+'“')
       }
       alt.push(z);anzahl++
     }
   }
   // Beschriftung der nativen Regler in echten Textzeilen messen. Die Folgewahl
   // kann deutlich länger sein als der Ausgangswert. Ein Überlauf im umgebenden
   // Element allein beweist weder einen Fehler noch die Lesbarkeit.
   const einheiten=[...document.querySelectorAll('input[type="range"]')],fragmente=[]
   const wurzeln=new Set()
   for(const e of einheiten){
     let p=e.parentElement
     if(!p)continue
     while(p.parentElement&&p.parentElement!==document.body&&p.parentElement.querySelectorAll('input[type="range"]').length===1)p=p.parentElement
     if(p!==document.body)wurzeln.add(p)
   }
   for(const el of wurzeln){
     const wandere=document.createTreeWalker(el,NodeFilter.SHOW_TEXT)
     let t
     while((t=wandere.nextNode())){
       const v=t.nodeValue,wert=v.trim()
       if(!wert||!t.parentElement||t.parentElement.closest('script,style,svg'))continue
       const art=getComputedStyle(t.parentElement)
       if(art.visibility==='hidden'||art.display==='none'||Number(art.opacity)===0)continue
       const r=document.createRange(),n=v.indexOf(wert)
       r.setStart(t,n);r.setEnd(t,n+wert.length)
       for(const rect of r.getClientRects()){
        if(rect.width<1||rect.height<2)continue
        const s=wert.slice(0,40)
        for(const z of fragmente){
          if(t===z.t)continue
          const a=Math.min(rect.right,z.b.right)-Math.max(rect.left,z.b.left),b=Math.min(rect.bottom,z.b.bottom)-Math.max(rect.top,z.b.top)
          if(a>2&&b>Math.min(rect.height,z.b.height)*.48)fehler.push('Reglertexte überdecken sich: „'+z.s+'“ und „'+s+'“')
        }
        fragmente.push({s,b:rect,t})
        if(rect.left< -1.5||rect.right>innerWidth+1.5)fehler.push('Reglertext außerhalb der Ansicht: „'+s+'“')
       }
     }
   }
   return {tafeln,anzahl,wechsel,reglerzeilen:fragmente.length,fehler:[...new Set(fehler)],hinweise:[...new Set(hinweise)]}
 }})
 Object.defineProperty(window,'__swpPruefeSchrift',{value:async()=>{
   let e=window.__swpSchrift()
   const zwischen=[]
   for(let i=0;e.wechsel.length&&i<4;i++){
     zwischen.push(e.wechsel)
     await new Promise(fertig=>{
       const u=setTimeout(fertig,110)
       requestAnimationFrame(()=>{clearTimeout(u);fertig()})
     })
     e=window.__swpSchrift()
   }
   return zwischen.length?{...e,zwischen}:e
 }})
})()
