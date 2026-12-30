"""Feste Aufgaben vor langen Versuchsreihen im schmalen Player durchsehen. Keine Bewertung."""
import argparse,hashlib,json,shutil,time
from pathlib import Path
from grundformen import read,userpage,startbild,pruefsicht,sync_playwright

def auswahl(src,frueher=None,ids=None):
 p=read(src)
 fest=[g for g in p['fragments'] if g['shell']!='app' and not g.get('formula')]
 liste=[g['id'] for g in fest]
 if len(liste)!=len(set(liste)):raise ValueError('Doppelte Kennung')
 if frueher and ids:raise ValueError('Entweder die Vorfassung oder eine Auswahl angeben.')
 if frueher:
  from delta import plan
  d=plan(frueher,src)
  if d['entfernt']:raise ValueError('Entfernte Aufgaben erst klären.')
  ids=d['pruefen']['fest']
 if ids is not None and (len(ids)!=len(set(ids)) or set(ids)-set(liste)):
  raise ValueError('Nur eindeutige feste Aufgaben ohne Formeln nennen.')
 return [g for g in fest if ids is None or g['id'] in ids]

def messen(src,vorlage,ziel,frueher=None,ids=None,bilder=False,alle_medien=False):
 dst=Path(ziel)
 dst.mkdir(parents=True,exist_ok=False)
 zeit=time.monotonic()
 sha=lambda f:hashlib.sha256(Path(f).read_bytes()).hexdigest()
 p={'sha256':sha(src),'vorlage':sha(vorlage),'breite':320,'hoehe':620,'modus':'dark','auswahl':'Änderungen' if frueher else 'Auswahl' if ids is not None else 'Alle festen Aufgaben ohne Formeln','freigabe':False,'stufen':[],'seitenfehler':[]}
 if frueher:p['vorher']=sha(frueher)
 fest=auswahl(src,frueher,ids)
 soll=[(g['id'],n) for g in fest for n in range(1,len(g.get('stufen',[]))+2)]
 def stand():
  p['untersucht']=len(p['stufen'])
  p['befunde']=[(r['id'],r['stufe']) for r in p['stufen'] if 'fehler' in r]
  p['vollzaehlig']=[(r['id'],r['stufe']) for r in p['stufen']]==soll
  p['sekunden']=round(time.monotonic()-zeit,2)
  (dst/'Ansichten.json').write_text(json.dumps(p,ensure_ascii=False,indent=2))
 stand()
 if not fest:return p
 probe=Path(__file__).with_name('sichtfeld.js').read_text()
 with sync_playwright() as pw:
  b=pw.chromium.launch(executable_path=shutil.which('chromium'))
  seite,tasks=userpage(b,src,Path(vorlage).read_text(),[g['id'] for g in fest],320,620,'dark',p['seitenfehler'],vorschau=p,alle_medien=alle_medien)
  for ix,g in enumerate(tasks):
   if ix:seite.locator('.pruefseite-stand:visible').get_by_text('›',exact=True).click()
   for n,t in enumerate([g,*g.get('stufen',[])],1):
    r={'id':g['id'],'stufe':n}
    try:
     if g.get('stufen'):seite.locator('.pruefseite-stand:visible').get_by_text(f'Stufe {n}',exact=True).click()
     r['sicht']=startbild(seite,t,probe)
     pruefsicht(r['sicht'])
    except Exception as e:
     r['fehler']=str(e)[:280] or type(e).__name__
    if bilder or 'fehler' in r:
     r['bild']=f'{ix+1:04d}-{n}.png'
     seite.screenshot(path=dst/r['bild'])
    p['stufen'].append(r)
   stand()
  seite.close();b.close()
 if sha(src)!=p['sha256'] or sha(vorlage)!=p['vorlage']:raise ValueError('Paket oder Vorlage während des Tests geändert.')
 stand()
 return p
def sicher(p):
 if not p['vollzaehlig'] or p['befunde'] or p['seitenfehler']:raise ValueError('Schmale Ansicht prüfen. Befunde in Ansichten.json und den Bildern.')
if __name__=='__main__':
 arg=argparse.ArgumentParser(description=__doc__)
 for name in ['paket','vorlage','ziel']:arg.add_argument(name,type=Path)
 opt=arg.add_mutually_exclusive_group()
 opt.add_argument('--vorher',type=Path)
 opt.add_argument('--ids',nargs='+')
 arg.add_argument('--bilder',action='store_true',help='Zusätzlich auch alle unauffälligen Ansichten speichern.')
 arg.add_argument('--alle-medien',action='store_true',help='Zur Gegenprobe auch unbenutzte Medien im Prüfbild mitgeben.')
 a=arg.parse_args()
 p=messen(a.paket,a.vorlage,a.ziel,a.vorher,a.ids,a.bilder,a.alle_medien)
 print('Feste Aufgaben bei 320 Pixeln',p['untersucht'],p['befunde'],p['sekunden'])
 sicher(p)
