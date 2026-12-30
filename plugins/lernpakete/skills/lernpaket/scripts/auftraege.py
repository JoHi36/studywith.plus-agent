"""Schnelltest der Fragezeilen und sichtbaren Bedienbereiche bei 320, 390 oder 1280 Pixeln. Die ergänzende Auflösung ersetzt keinen vollständigen Wertungstest."""
import argparse,sys,hashlib,shutil,json
from pathlib import Path
from grundformen import read,userpage,sync_playwright
from bedienblick import bedienblick
def antwortprobe(pg,f,stufe,modus):
 felder=stufe['inputs']
 regler=f.locator('input[type=range]')
 if len(felder)!=regler.count() or any(q['kind']!='number' or 'expected' not in q for q in felder):
  raise ValueError('Andere Eingabe oder eigene Wertung. Auflösung einzeln bedienen und belegen.')
 gesendet=[]
 for i,q in enumerate(felder):
  ziel=q['expected']
  wert=max([q['min'],q['max']],key=lambda x:abs(x-ziel)) if modus=='falsch' and i==0 else ziel
  if wert==q.get('start',q['min']):
   regler.nth(i).press('End' if wert!=q['max'] else 'Home')
   pg.wait_for_timeout(90)
   assert f.evaluate('id=>plus.value(id)',q['id'])!=wert,'Regler reagiert nicht'
  regler.nth(i).evaluate("(e,v)=>{e.value=v;e.dispatchEvent(new Event('input',{bubbles:true}))}",wert)
  pg.wait_for_timeout(70)
  gesendet.append(wert)
 pg.wait_for_timeout(340)
 werte=f.evaluate("plus.inputs.map(a=>plus.value(a.id))")
 assert len(werte)==len(gesendet) and all(abs(x-y)<1e-6 for x,y in zip(werte,gesendet)),'Eingabe nicht übernommen'
 pg.locator('button.ds-rate.is-flip:not(.is-next)').last.click(timeout=5500)
 f.wait_for_function('()=>window.plus&&plus.open===true',timeout=3400)
 pg.wait_for_timeout(450)
 rueck=f.evaluate("""() => {
  const fehler=[]
  for(const e of document.querySelectorAll('.only-open,[role="status"],[aria-live="polite"]')){
    const r=e.getBoundingClientRect()
    if(!r.width||!r.height||!e.innerText?.trim())continue
    if(e.scrollWidth>e.clientWidth+1&&e.clientWidth||r.left< -1||r.top< -1||r.right>innerWidth+1||r.bottom>innerHeight+1)fehler.push('Erklärung außerhalb der Lernfläche')
  }
  return {fehler,werte:plus.inputs.map(a=>plus.result(a.id)?.answered)}
 }""")
 assert all(isinstance(x,(float,int)) and abs(x-y)<1e-6 for x,y in zip(rueck['werte'],gesendet)),'Andere Eingabe bewertet'
 text=f.evaluate('()=>window.__swpPruefeSchrift()')
 if stufe.get('play') and f.evaluate('plus.live'):
  rueck['bedienung']=bedienblick(f)
  rueck['fehler']+=rueck['bedienung']['fehler']
 rueck['schrift']=text
 rueck['fehler']+=text['fehler']
 return rueck

def main():
 a=argparse.ArgumentParser()
 a.add_argument('paket',type=Path);a.add_argument('vorlage',type=Path);a.add_argument('ziel',type=Path)
 a.add_argument('--ids',nargs='*')
 a.add_argument('--breite',type=int,choices=[320,390,1280],default=320)
 a.add_argument('--antwort',choices=['gut','falsch'],help='Bei numerischen Mini-Apps zusätzlich Text und Antwort nach Auswertung messen')
 a.add_argument('--thema',choices=['dark','light'],default='dark')
 x=a.parse_args()
 data=read(x.paket)
 ids=x.ids or [f['id'] for f in data['fragments']]
 tmpl=x.vorlage.read_text();probe=Path(__file__).with_name('sichtfeld.js').read_text()
 w=x.breite;h={320:620,390:784,1280:900}[w]
 x.ziel.mkdir(exist_ok=True,parents=True)
 report=dict(sha256=hashlib.sha256(x.paket.read_bytes()).hexdigest(),breite=w,schema=x.thema,antwort=x.antwort,offen={},hinweise=[],schrift={},untersucht=0,seitenfehler=[])
 with sync_playwright() as pw:
  b=pw.chromium.launch(executable_path=shutil.which('chromium'))
  pg,tasks=userpage(b,x.paket,tmpl,ids,w,h,x.thema,report['seitenfehler'])
  for i,t in enumerate(tasks):
   if i:pg.locator('.pruefseite-stand:visible').get_by_text('›',exact=True).click()
   n=3 if t.get('formula') else 1+len(t.get('stufen',[]))
   for j in [*range(2,n+1),1]:
    try:
     alt=len(report['seitenfehler'])
     if n>1:pg.locator('.pruefseite-stand:visible').get_by_text('Stufe '+str(j),exact=True).click()
     pg.locator('[data-fragment-player="'+t['id']+'"]').first.wait_for(state='visible')
     pg.wait_for_timeout(435 if t['shell']=='app' else 150)
     pg.evaluate('document.fonts.ready.then(()=>true)')
     stufe=t if j==1 or t.get('formula') else t['stufen'][j-2]
     if stufe.get('question') and not t.get('formula'):
      assert stufe['question'].split()[0] in pg.locator('body').inner_text(),'Auftrag fehlt'
     z=pg.evaluate(probe)
     if any(z[key] for key in z if key!='bereiche'):
      pg.wait_for_timeout(550);z=pg.evaluate(probe)
     if t['shell']=='app':
      from player import wait_frame
      f=wait_frame(pg)
      stufe=t if j==1 else t['stufen'][j-2]
      assert f.evaluate('plus.inputs.map(a=>a.id)')==[a['id'] for a in stufe['inputs']],'Regler einer anderen Stufe'
      lage=bedienblick(f)
      if lage['fehler']:z['regler']=lage['fehler']
      probeSchrift=f.evaluate('()=>window.__swpPruefeSchrift()')
      report['schrift'][t['id']+'-'+str(j)]=probeSchrift
      if probeSchrift['fehler']:z['schrift']=probeSchrift['fehler']
      if x.antwort and not any(z[key] for key in z if key!='bereiche'):
       ergebnis=antwortprobe(pg,f,stufe,x.antwort)
       report['offen'][t['id']+'-'+str(j)]=ergebnis
       if ergebnis['fehler']:z['offen']=ergebnis['fehler']
     if len(report['seitenfehler'])>alt:z['laufzeit']=len(report['seitenfehler'])-alt
     if not any(z[key] for key in z if key!='bereiche'):
      report['untersucht']+=1
      continue
    except Exception as e:z={'fehler':str(e)[:184]}
    key=t['id']+'-'+str(j)
    pg.screenshot(path=x.ziel/(key+'.png'))
    report['hinweise'].append([key,z])
    print(key,str(z)[:217],flush=True)
   (x.ziel/'sicht.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
  b.close()
 print('Geprüft',report['untersucht'],'Hinweise',len(report['hinweise']),'Seitenfehler',len(report['seitenfehler']),flush=True)
 if report['hinweise'] or report['seitenfehler'] or not report['untersucht']:sys.exit(1)
if __name__=='__main__':main()
