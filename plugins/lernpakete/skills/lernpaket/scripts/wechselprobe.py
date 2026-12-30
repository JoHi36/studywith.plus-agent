"""Wechsel bei Einfügungen vor und nach dem geänderten Abschnitt im unveränderten lokalen Player.
Wählt aus der echten Kapitelreihenfolge aus. Nur als zusätzliche Probe, kein Beleg für den ganzen Band."""
import argparse,sys,json,shutil,hashlib
from pathlib import Path
from grundformen import read,userpage,startbild,sync_playwright
from player import wait_frame
from delta import kapitel
def ausschnitt(ids,neu,vorlauf=False):
 if not neu or len(set(ids))!=len(ids) or len(set(neu))!=len(neu) or not set(neu)<=set(ids):raise ValueError('Nur enthaltene, eindeutige Kennungen erlauben.')
 excerpt=sorted(set(k for i in neu for k in range(ids.index(i)-1,ids.index(i)+2) if 0<=k<len(ids)))
 zusaetzlich=[]
 if vorlauf:
  if not excerpt or excerpt[0]<1:raise ValueError('Vor der Auswahl liegt keine weitere Aufgabe.')
  zusaetzlich=[ids[excerpt[0]-1]]
  excerpt.insert(0,excerpt[0]-1)
 return excerpt,zusaetzlich

def probe(datei,player,dir,neu,breite,bestand=False,vorlauf=False,alle_medien=False):
 if type(alle_medien)!=bool:raise ValueError("Medienauswahl muss boolesch sein.")
 dir.mkdir(parents=True,exist_ok=False)
 p=read(datei);ids=list(kapitel(p))
 if [i['id'] for i in p['fragments']]!=ids:raise ValueError('Reihenfolge der Kapitel prüfen.')
 excerpt,zusaetzlich=ausschnitt(ids,neu,vorlauf)
 auswahl=[ids[i] for i in excerpt]
 rahmen=Path(__file__).with_name('sichtfeld.js').read_text()
 result=dict(sha256=hashlib.sha256(datei.read_bytes()).hexdigest(),player=hashlib.sha256(player.read_bytes()).hexdigest(),breite=breite,neu=neu,seitenfehler=[],wechsel=[],altbefunde=[],ok=False)
 if vorlauf:result.update(vorlauf=zusaetzlich)
 if bestand:
  result.update(vorpruefung=True,ausgangspunkt=list(neu),neu=[])
  neu=[]
 with sync_playwright() as pw:
  b=pw.chromium.launch(executable_path=shutil.which('chromium'))
  seite,items=userpage(b,datei,player.read_text(),auswahl,breite,{320:620,390:784,1280:900}[breite],'dark',result['seitenfehler'],vorschau=result,alle_medien=alle_medien)
  if alle_medien:
   m=result["medienauswahl"]
   if m["vorher"]!=m["nachher"] or m["nachher"]!=len(p.get("assets",[])):raise ValueError("Vergleich hat Medien verloren.")
   result["alle_medien"]=True
  for n,t in enumerate(items):
   id=t['id'];r=dict(id=id,position=excerpt[n]+1,uebergang=n>0 and excerpt[n-1]+1==excerpt[n],neu=id in neu,ok=False)
   result['wechsel'].append(r)
   try:
    if n:seite.locator('.pruefseite-stand:visible').get_by_text('›',exact=True).click()
    seite.wait_for_function('id=>Array.from(document.querySelectorAll("[data-fragment-player]")).some(e=>e.getAttribute("data-fragment-player")===id)',arg=id,timeout=4400)
    if t['shell']=='app':
     frame=wait_frame(seite);seite.wait_for_timeout(470)
     r['regler']=frame.evaluate('plus.inputs.map(i=>i.id)')
     r['initial']=frame.evaluate('plus.live&&!plus.open&&plus.inputs.every(i=>!plus.result(i.id))')
     if not r['initial'] or r['regler']!=[q['id'] for q in t['inputs']]:raise ValueError('Ein altes Ergebnis oder andere Eingabe sichtbar.')
     r['schrift']=frame.evaluate('()=>window.__swpSchrift()')
     if r['schrift']['fehler']:raise ValueError('Modellbeschriftung prüfen.')
    else:
     seite.wait_for_timeout(500)
     r['sicht']=seite.evaluate(rahmen)
     if any(v for k,v in r['sicht'].items() if k!='bereiche'):
      if id in neu:raise ValueError('Erreichbarkeit der neuen Aufgabe prüfen.')
      result['altbefunde'].append(id)
    r['ok']=True
   except Exception as e:r['fehler']=str(e)[:172]
   seite.screenshot(path=dir/(str(n+1)+'.png'))
   print(id,r.get('fehler','OK'),flush=True)
  seite.close();b.close()
 result['ok']=not result['seitenfehler'] and all(t['ok'] for t in result['wechsel']) and [q['id'] for q in result['wechsel']]==auswahl
 if bestand and result['altbefunde']:result['ok']=False
 (dir/'Uebergaenge.json').write_text(json.dumps(result,ensure_ascii=False,indent=2))
 return result
if __name__=='__main__':
 arg=argparse.ArgumentParser(description=__doc__)
 for name in ['paket','vorlage','ziel']:arg.add_argument(name,type=Path)
 arg.add_argument('--ids',nargs='+',required=True)
 arg.add_argument('--breite',type=int,choices=[320,390,1280],default=320)
 arg.add_argument('--bestand',action='store_true',help='Bestehende Aufgaben samt Nachbarn vor der Bearbeitung auf schlecht erreichbare Stellen prüfen.')
 arg.add_argument('--vorlauf',action='store_true',help='Zusätzlich die echte Aufgabe vor dem Ausschnitt mitprüfen. Ein gesonderter Kaltstartbefund bleibt bestehen.')
 arg.add_argument('--alle-medien',action='store_true',help='Alle Paketmedien im Ausschnitt behalten. Aufgabenfolgen und Einstieg getrennt protokollieren.')
 p=arg.parse_args();d=probe(p.paket,p.vorlage,p.ziel,p.ids,p.breite,p.bestand,p.vorlauf,p.alle_medien)
 if d.get('altbefunde'):print('Vorhandene Aufgaben prüfen',*d['altbefunde'])
 if not d['ok']:raise SystemExit(1)
