"""Verknüpft unveränderte Teilprüfungen, ohne sie als Vollprüfung des Endprodukts auszugeben.
Werden Quellen oder Daten am Paket geändert, ist neu zu prüfen. Abschnitte und Übergänge separat prüfen."""
from pathlib import Path
from collections import Counter
import json,argparse,hashlib
from delta import abhaengig,index
from abnahme import review
from pruefen import validate
def pruefe(wert,text):
 if not wert:raise ValueError(text)
def inhalt(x):
 b=Path(x).read_bytes()
 return json.loads(b),hashlib.sha256(b).hexdigest()
def kern(d):
 return {k:x for k,x in d.items() if k not in ('sections','fragments','assets')}
def deckung(ziel,proben,ersatz=()):
 validate(ziel)
 # Eine ausgewiesene Nachprüfung darf eine ältere Fassung derselben Aufgabe ablösen.
 neu=set(ersatz)
 pruefe(neu<=set(proben),'Nachprüfung nicht in der Liste der Prüfgruppen.')
 abgeloest=Counter(t['id'] for h in neu for t in proben[h]['fragments'])
 alt=Counter(t['id'] for h in proben if h not in neu for t in proben[h]['fragments'])
 pruefe(all(v==1 and alt[k]==1 for k,v in abgeloest.items()),'Für jeden Ersatz genau eine alte und eine neue Prüfung angeben.')
 soll=index(ziel['fragments']);bilder=index(ziel.get('assets',[]));eigentuemer={}
 for h,s in proben.items():
  validate(s)
  pruefe(kern(s)==kern(ziel),'Paketkopf oder gemeinsame Daten weichen ab.')
  daten=index(s.get('assets',[]))
  for f in s['fragments']:
   k=f['id']
   if h not in neu and k in abgeloest:continue
   pruefe(k not in eigentuemer,'Prüfgruppen überschneiden sich bei '+k)
   pruefe(soll.get(k)==f,'Andere Aufgabe oder Stufen bei '+k)
   gebraucht,extern=abhaengig(f,bilder.keys()|daten.keys())
   pruefe(not extern,'Externe Quelle gesondert prüfen bei '+k)
   pruefe(all(x in bilder and daten.get(x)==bilder[x] for x in gebraucht),'Abhängige Medien abweichend bei '+k)
   eigentuemer[k]=h
 pruefe(set(eigentuemer)==set(soll),'Nicht geprüfte Aufgaben '+', '.join(sorted(set(soll)-set(eigentuemer))[:8]))
 return eigentuemer
def verbinden(zieldatei,paare,ersatz=()):
 ziel,h=inhalt(zieldatei);tests={};summen={};spieler=set();folgen=[];ordnerliste={}
 paare=list(paare);ersatz=list(ersatz)
 for i,(kandidat,ordner) in enumerate(paare+ersatz):
  p,d=inhalt(kandidat);pruefe(d not in tests,'Identische Teilprüfung mehrfach angegeben.')
  r=review(Path(kandidat),[Path(ordner)])
  pruefe(r['sha256']==d and r['vollstaendigFuerExpliziteStufen'] and not r['separatPruefen'] and not r['fehler'] and not r['fehlen'] and r['protokollierteVersuche']==r['erwarteteVersuche']==r['erfolgreich'],'Unvollständige oder doppelte Versuche zu '+str(kandidat))
  if (Path(ordner)/'Lauf.json').is_file():
   from protokolle import lesen
   spieler.add(lesen(Path(kandidat),Path(ordner))['vorlage'])
  else:spieler.add(None)
  if i>=len(paare):folgen.append(d)
  tests[d]=p;summen[d]=r;ordnerliste[d]=Path(ordner)
 pruefe(len(spieler)==1,'Prüfgruppen mit verschiedenen oder nur teilweise belegten Playerständen.')
 e=deckung(ziel,tests,folgen)
 wertung={}
 for d,r in summen.items():
  enthalten=[k for k,g in e.items() if g==d]
  n=r['erfolgreich']
  if len(enthalten)!=len(tests[d]['fragments']):
   einzeln=Counter()
   for f in ordnerliste[d].rglob('bericht.json'):
    q=inhalt(f)[0]
    pruefe(q['sha256']==d and not q.get('seitenfehler'),'Geänderter Testbericht.')
    einzeln.update(v['id'] for v in q['versuche'] if v['ok'] is True)
   pruefe(sum(einzeln.values())==n and set(einzeln)==set(index(tests[d]['fragments'])),'Fehlende oder fremde Aufgabe in der Einzelwertung.')
   n=sum(einzeln[k] for k in enthalten)
  wertung[d]=dict(aktuell=n,ersetzt=r['erfolgreich']-n,aufgaben=enthalten)
 return dict(sha256=h,vorlage=next(iter(spieler)),anzahl=len(e),versuche=sum(r['aktuell'] for r in wertung.values()),wertung=wertung,ersatz=folgen,gruppen=summen,zuordnung=e,grenze='Alle enthaltenen Aufgaben und ihre Medien sind inhaltsgleich mit den getrennt geprüften Teilpaketen. Das belegt keine Prüfung der gemeinsamen Navigation, etwaiger Altdaten oder des Servers.')
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('ziel',type=Path);p.add_argument('--gruppe',nargs=2,action='append',required=True)
 p.add_argument('--ersatz',nargs=2,action='append',default=[],help='Komplette Prüfung der geänderten Aufgaben mit ihren alten Kennungen, ohne neue Aufgaben.')
 z=p.parse_args();print(json.dumps(verbinden(z.ziel,z.gruppe,z.ersatz),ensure_ascii=False,indent=2))
