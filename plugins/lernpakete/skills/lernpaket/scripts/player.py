"""Reproduzierbare Tests am Originalplayer, offline. Führt keinerlei Upload aus.
Aufruf und Grenzen siehe references/pruefung.md. Für numerische plus.control-Eingaben.
"""
import json,argparse,hashlib,copy,sys,os,time,traceback,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright
from pruefen import read
from qualitaet import kontakt
from bedienblick import bedienblick
sizes=[(320,620),(390,784),(1280,900)]
def shortview(package,ids):
    p=copy.deepcopy(package)
    seq=[f for f in p['fragments'] if f.get('shell')=='app' and (not ids or f['id'] in ids)]
    if not seq: raise ValueError('Keine ausgewählten Mini-Apps')
    p['sections']=[dict(id='review',title=p['title'],fragments=[f['id'] for f in seq])]
    p['fragments']=seq
    return p
def meldungen(pg):
    """Diagnose für Einzelfenster, zählt nur Startsignale im lokalen Originalplayer."""
    try:
        oben=pg.evaluate('window.__swpStart?.()') or {}
        unten=[x.evaluate('window.__swpStart?.()') or {} for x in pg.frames[1:] if not x.is_detached()]
        if len(unten)!=1 or len(oben.get('bereit',[]))!=1 or 'daten' not in unten[0]:
            return 'Startspur nicht eindeutig'
        m=unten[0]
        if not m['daten']:
            return 'ready empfangen, kein load im Rahmen' if oben['bereit'][0] else 'kein ready im Player und kein load im Rahmen'
        return f"load empfangen, {m['felder']} Datenfelder, {m['zustaende']} state-Meldungen"
    except Exception:
        return 'Startspur nicht verfügbar'
def wait_frame(pg):
    for _ in range(160):
        pg.wait_for_timeout(85)
        try:
            if len(pg.frames)<2:continue
            for f in reversed(pg.frames[1:]):
                if not f.is_detached() and f.evaluate("!!(window.plus && plus.inputs.length && document.body.childElementCount>0)") and f.locator('input[type=range]').first.is_visible():return f
        except Exception:continue
    raise ValueError('Kein numerischer Regler bereit · '+meldungen(pg))
def gezeichnet(frame,offen=False):
    """Erst messen, wenn Layout, Webfonts und der tatsächliche Playerzustand bereit sind."""
    if offen:
        # Der Host blendet die Auflösung länger ein als die Szene selbst. Der Fokus allein ist kein Sichtnachweis.
        frame.page.wait_for_function("""() => document.querySelector('.ds-rate.is-next') &&
          !document.getAnimations().some(a=>a.playState==='running'&&a.effect&&a.effect.getComputedTiming().endTime<=1000)""",timeout=3000)
    frame.wait_for_function("""open=>window.plus && plus.open===open &&
      (open ? plus.inputs.every(a=>plus.result(a.id)) : plus.live) &&
      document.fonts.status==='loaded' && document.querySelectorAll('input[type=range]').length>0""",arg=offen,timeout=3200)
    frame.evaluate("""async () => {
      await document.fonts.ready
      const halte=performance.now()+2400
      let davor='', fest=0
      do {
        await new Promise(resolve=>requestAnimationFrame(resolve))
        const sichtbar=[...document.querySelectorAll('canvas,svg,input[type=range],.only-open,[role="status"]')].map(e=>{
          const r=e.getBoundingClientRect()
          return [r.left,r.top,r.width,r.height].map(v=>Math.round(v*2)).join(':')
        }).join(',')
        const wechsel=document.getAnimations().some(a=>a.playState==='running'&&a.effect&&a.effect.getComputedTiming().endTime<=600)
        fest=(!wechsel && sichtbar && sichtbar===davor)?fest+1:0
        if(fest>=2)return
        davor=sichtbar
      }while(performance.now()<halte)
      throw Error('Maße der Lernfläche nicht stabil')
    }""")
def wert_bereit(frame,a,v,anders=False):
    frame.wait_for_function("""([id,ziel,anders])=>{const v=plus.value(id)
      return typeof v==='number' && (anders?Math.abs(v-ziel)>1e-5:Math.abs(v-ziel)<1e-5)}""",arg=[a['id'],v,anders],timeout=1500)
def randbild(frame,a,k,errors):
    """Einen echten Zeichenzyklus am Reglerrand abwarten, bevor der nächste Eingriff ihn überschreibt."""
    phase=f"{a['id']} · {k}"
    wert=a[k]
    check=frame.evaluate("""async id => {
      const bild=()=>new Promise((resolve,reject)=>{
        const t=setTimeout(()=>reject(new Error('Kein Bild am Reglerrand')),1800)
        requestAnimationFrame(()=>{clearTimeout(t);resolve()})
      })
      await bild();await bild()
      const schrift=await window.__swpPruefeSchrift()
      return {id,wert:plus.value(id),offen:plus.open,aktiv:plus.live,
        ueberlauf:document.documentElement.scrollWidth-innerWidth,schrift}
    }""",a['id'])
    assert not errors,phase+' · Darstellungsfehler · '+' | '.join(errors)[:151]
    assert check['aktiv'] and not check['offen'] and abs(check['wert']-wert)<1e-5,phase+' · Wert nicht stabil'
    assert check['ueberlauf']<=1,phase+' · horizontaler Überlauf'
    assert not check['schrift']['fehler'],phase+' · '+str(check['schrift']['fehler'])[:157]
    check['grenze']=k
    return check

def modellbilder(auswahl,breite,thema):
    """Alle Fehlerbilder werden unabhängig von dieser Auswahl weiter gesichert."""
    if type(auswahl)is not bool or type(breite)is not int or breite not in (320,390,1280) or thema not in ('light','dark'):
        raise ValueError('Nur geprüfte Ansichten wählen.')
    return not auswahl or breite==390 or (breite==320 and thema=='dark')
def one(pg,f,t,out,width,height,theme,mode,index,*,bilder=True):
    errors=[]
    def failed(err):errors.append(str(err)[:240])
    pg.on('pageerror',failed)
    pg.locator('.pruefseite-stand:visible').get_by_text('Stufe '+str(index),exact=True).click(timeout=3200)
    frame=wait_frame(pg)
    gezeichnet(frame)
    assert t['question'].split()[0] in pg.locator('body').inner_text(),'Auftrag fehlt'
    befund=pg.evaluate(Path(__file__).with_name('sichtfeld.js').read_text())
    assert befund['bereiche']>0 and not any(befund[k] for k in befund if k!='bereiche'),'Abstände in der Lernfläche prüfen '+str(befund)[:194]
    fields=[a for a in t['inputs'] if a['kind']!='score']
    if any(a['kind']!='number' or 'expected' not in a for a in fields) or len(t['inputs'])!=len(fields):
        raise ValueError('Dieser Eingabetyp braucht einen eigenen Bedienversuch. Keine automatische Freigabe.')
    controls=frame.locator('input[type=range]')
    assert controls.count()==len(fields),'Eingaben und Regler weichen ab'
    assert frame.evaluate("plus.live&&!plus.open&&plus.inputs.every(a=>!plus.result(a.id))"),'Lösung offen oder Versuch nicht bedienbar'
    prefix=out/(f['id']+'-'+str(index))
    def shot(suffix):
        if bilder:pg.screenshot(path=str(prefix)+'-'+suffix+'.png',timeout=6500)
    def state():
        return frame.evaluate("""() => ({w:innerWidth,h:innerHeight,x:document.documentElement.scrollWidth-innerWidth,
         theme:plus.color('text-primary'),keys:plus.inputs.map(a=>a.id),values:plus.inputs.map(a=>plus.value(a.id)),
         controls:[...document.querySelectorAll('input[type=range]')].map(e=>{let b=e.getBoundingClientRect();return [Math.round(b.width),Math.round(b.height),Math.round(b.bottom)]}),
         frames:[...document.querySelectorAll('canvas,svg')].map(e=>{let b=e.getBoundingClientRect();return [Math.round(b.width),Math.round(b.height)]})})""")
    schrift={}
    def messen(phase):
        eintrag=frame.evaluate('() => window.__swpPruefeSchrift()')
        schrift[phase]=eintrag
        assert not eintrag['fehler'],phase+' · '+str(eintrag['fehler'])[:197]
    init=state()
    init['bedienung']=bedienblick(frame)
    assert not init['bedienung']['fehler'],'Vor dem Bewerten · '+str(init['bedienung']['fehler'])[:137]
    messen('start')
    assert [a['id'] for a in fields]==init['keys'],'Eingabereihenfolge prüfen'
    assert init['x']<=1,'Horizontaler Überlauf'
    assert all(abs(float(a['start'])-float(v))<1e-5 for a,v in zip(fields,init['values'])),'Zurücksetzen prüfen'
    for ctrl,item in zip(init['controls'],fields):
        hinweis=kontakt(item,ctrl[0])
        assert not hinweis, item['label']+' · '+str(ctrl[0])+' px · '+str(hinweis)
    assert init['frames'] and any(x[0]>=100 and x[1]>=85 for x in init['frames']),'Keine erkennbare Darstellung'
    if mode=='gut' or width==390:shot('vor')
    expected=[];submitted=[];grenzen=[]
    for j,a in enumerate(fields):
        ctl=controls.nth(j)
        ctl.press('End',timeout=2400);wert_bereit(frame,a,a['max'])
        assert abs(frame.evaluate('id=>plus.value(id)',a['id'])-a['max'])<1e-5,'Ende nicht erreichbar'
        if mode=='gut':grenzen.append(randbild(frame,a,'max',errors))
        ctl.press('Home');wert_bereit(frame,a,a['min'])
        if mode=='gut':grenzen.append(randbild(frame,a,'min',errors))
        assert abs(frame.evaluate('id=>plus.value(id)',a['id'])-a['min'])<1e-5,'Anfang nicht erreichbar'
        if width<600:
            b=ctl.bounding_box();assert b and b['width']>=44,'Zu kurzes Berührungsziel'
            pg.touchscreen.tap(b['x']+b['width']*.64,b['y']+b['height']*.5);wert_bereit(frame,a,a['min'],True)
            assert frame.evaluate('id=>plus.value(id)',a['id'])!=a['min'],'Berührung ohne Reaktion'
        badfield=0 if mode in ('erstes','einzeln','multierstes') else len(fields)-1 if mode=='letztes' else int(mode[4:]) if mode.startswith('feld') else -1
        good=mode=='gut' or (mode!='daneben' and badfield!=j)
        v=a['expected'] if good else max([a['min'],a['max']],key=lambda x:abs(x-a['expected']))
        ctl.evaluate("(e,v)=>{e.value=v;e.dispatchEvent(new Event('input',{bubbles:true}))}",v)
        wert_bereit(frame,a,v);expected.append(good);submitted.append(v)
    gezeichnet(frame)
    changed=state()
    assert all(abs(v-a)<1e-5 for v,a in zip(changed['values'],submitted)),'Zielwert verfehlt'
    assert changed['x']<=1,'Überlauf nach Eingriff'
    assert frame.evaluate("!plus.open&&plus.inputs.every(a=>!plus.result(a.id))"),'Ergebnis vor Prüfen sichtbar'
    messen('eingriff')
    if mode=='gut':shot('eingriff')
    pg.locator('button.ds-rate.is-flip').last.click(timeout=3600);gezeichnet(frame,True)
    assert frame.evaluate('plus.open'),'Prüfen hat keine Auswertung ausgelöst'
    result=frame.evaluate('plus.inputs.map(a=>plus.result(a.id))')
    assert all(r and abs(r['answered']-v)<1e-5 and (r['share']==1)==yes for r,yes,v in zip(result,expected,submitted)),'Wertung pro Eingabe fehlerhaft'
    assert frame.evaluate('document.documentElement.scrollWidth<=innerWidth+1'),'Überlauf in Rückmeldung'
    feedback=frame.evaluate("""() => {
        let visible=[...document.querySelectorAll('.only-open,[role="status"],[aria-live="polite"]')].map(e=>{
          let r=e.getBoundingClientRect();
          return {text:e.innerText?.trim().slice(0,220),x:r.left,y:r.top,w:r.width,h:r.height,over:!!(e.scrollWidth>e.clientWidth+1&&e.clientWidth)}
        }).filter(e=>e.text&&e.w>0&&e.h>0);
        return {sichtbar:visible,ueberlauf:visible.some(e=>e.over||e.x< -1||e.x+e.w>innerWidth+1||e.y< -1||e.y+e.h>innerHeight+1)}
    }""")
    assert not feedback['ueberlauf'],'Erklärung im Modell abgeschnitten'
    messen('offen')
    shot('offen')
    if t.get('play') and frame.evaluate('plus.live'):
        feedback['bedienung']=bedienblick(frame)
        assert not feedback['bedienung']['fehler'],'Nach dem Bewerten · '+str(feedback['bedienung']['fehler'])[:135]
        ctl=controls.first
        ctl.press('Home' if submitted[0]!=fields[0]['min'] else 'End');wert_bereit(frame,fields[0],submitted[0],True)
        assert frame.evaluate('plus.value(plus.inputs[0].id)')!=submitted[0],'Ausprobieren gesperrt'
        assert frame.evaluate('plus.inputs.map(a=>plus.result(a.id))')==result,'Ursprüngliche Antwort verändert'
    pg.remove_listener('pageerror',failed)
    assert not errors,' | '.join(errors)
    return dict(start=init,nachher=changed,ergebnis=result,aufloesung=feedback,beschriftung=schrift,grenzen=grenzen)
def run(browser,template,pack,orig,dest,w,h,theme,mode,*,auswahl=False):
    bilder=modellbilder(auswahl,w,theme)
    out=dest/(str(w)+'-'+theme+'-'+mode);out.mkdir(exist_ok=True,parents=True)
    file=out/'bericht.json'
    report={'sha256':orig,'abmessungen':[w,h],'modus':mode,'schema':theme,'versuche':[]}
    if auswahl:report['regelbilder']=bilder
    bad=0
    pg=browser.new_page(viewport=dict(width=w,height=h),locale='de-DE',color_scheme=theme,has_touch=w<600,reduced_motion='reduce' if w>800 and mode!='gut' else 'no-preference')
    pg.add_init_script(path=Path(__file__).with_name('beschriftung.js'))
    pg.set_default_timeout(3700);pg.set_default_navigation_timeout(35000)
    html=template.replace('id="paket">null','id="paket">'+json.dumps(pack,ensure_ascii=False).replace('<',r'\u003c'))
    pg.route('**/*',lambda r:r.fulfill(body=html,content_type='text/html') if r.request.url=='http://localhost/test' else r.abort())
    pg.goto('http://localhost/test');pg.wait_for_timeout(900)
    for num,f in enumerate(pack['fragments']):
        if num:pg.locator('.pruefseite-stand:visible').get_by_text('›',exact=True).click(timeout=7000);pg.wait_for_timeout(280)
        stages=[f,*f['stufen']]
        for level in [2,3,1]:
            inputs=stages[level-1]['inputs']
            if mode.startswith('feld') and int(mode[4:])>=len(inputs)-1:continue
            if mode in ('letztes','daneben','multierstes') and len(inputs)==1:continue
            if mode=='einzeln' and len(inputs)!=1:continue
            entry={'id':f['id'],'stufe':level,'ok':False}
            try:
                entry.update(one(pg,f,stages[level-1],out,w,h,theme,mode,level,bilder=bilder));entry['ok']=True
            except Exception as e:
                entry['fehler']=str(e)[:280] or traceback.format_exc()[-240:];bad+=1
                try:pg.screenshot(path=out/(f['id']+'-'+str(level)+'-FEHLER.png'),timeout=3500)
                except Exception:pass
            report['versuche'].append(entry);file.write_text(json.dumps(report,ensure_ascii=False,indent=2))
            print(out.name,f['id'],level,entry.get('fehler','OK'),flush=True)
    pg.close()
    return bad
def main():
    a=argparse.ArgumentParser()
    a.add_argument('paket',type=Path);a.add_argument('vorlage',type=Path);a.add_argument('ziel',type=Path)
    a.add_argument('--ids',nargs='*');a.add_argument('--breite',type=int,choices=[w for w,h in sizes]);a.add_argument('--thema',choices=['dark','light']);a.add_argument('--modus',choices=['gut','erstes','letztes','daneben'])
    a.add_argument('--modellbilder',action='store_true',help='Reguläre App-Bilder auf 390 px in beiden Schemata und 320 px dunkel begrenzen. Fehler immer fotografieren.')
    z=a.parse_args();sha=hashlib.sha256(z.paket.read_bytes()).hexdigest();p=shortview(read(z.paket),z.ids)
    tmpl=z.vorlage.read_text();assert tmpl.count('id="paket">null')==1,'Prüfvorlage hat sich geändert'
    if z.ids:assert sorted(z.ids)==sorted(k['id'] for k in p['fragments']),'Eine ausgewählte Aufgabe fehlt'
    count=0
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path=shutil.which('chromium'),args=['--enable-unsafe-swiftshader'])
        for w,h in sizes:
            if z.breite and z.breite!=w:continue
            for theme in ([z.thema] if z.thema else ['light','dark']):
                maxfields=max(len(a['inputs']) for f in p['fragments'] for a in [f,*f['stufen']])
                modes=['gut','erstes']+['feld'+str(i) for i in range(1,maxfields-1)]+(['letztes'] if maxfields>1 else [])
                for mode in ([z.modus] if z.modus else modes):
                    count+=run(browser,tmpl,p,sha,z.ziel,w,h,theme,mode,auswahl=z.modellbilder)
        browser.close()
    sys.exit(1 if count else 0)
if __name__=='__main__':main()
