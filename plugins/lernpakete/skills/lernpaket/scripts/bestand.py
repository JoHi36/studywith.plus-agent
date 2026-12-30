"""Abgrenzen, was bei einer reinen Erweiterung erneut im Player geprüft werden muss."""
from pathlib import Path
import argparse,hashlib,json
from delta import kapitel,abhaengig
from pruefen import validate
def check(ok,grund):
 if not ok:raise ValueError(grund)
def rest(d):return {k:v for k,v in d.items() if k not in ('fragments','assets','sections')}
def stand(alt,neu,probe):
 # Ein Altbestand kann frühere Aufgabentypen enthalten. Nur die Erweiterung braucht die aktuelle Struktur.
 for p in (alt,neu,probe):
  ids=[t['id'] for t in p['fragments']]
  check(ids and len(ids)==len(set(ids)) and (not p.get('sections') or list(kapitel(p))==ids),'Kapitelreihenfolge und eindeutige Kennungen prüfen')
  def flach(ch):
   for c in ch:
    yield from c.get('fragments',[])
    yield from flach(c.get('sections',[]))
  check(not p.get('sections') or list(flach(p['sections']))==ids,'Doppelte oder fehlende Kapitelverknüpfung')
  check(rest(p)==rest(alt),'Paketdaten geändert')
  assets=p.get('assets',[])
  check(len(set(a['id'] for a in assets))==len(assets),'Doppelte Medienkennung')
 validate(probe)
 a={t['id']:t for t in alt['fragments']};b={t['id']:t for t in neu['fragments']}
 check([i for i in b if i in a]==list(a),'Aufgabe entfernt oder verschoben')
 def ohne_zusatz(ch):
  return [{**c,**({'fragments':[i for i in c['fragments'] if i in a]} if 'fragments' in c else {}),**({'sections':ohne_zusatz(c['sections'])} if 'sections' in c else {})} for c in ch]
 check(alt.get('sections',[])==ohne_zusatz(neu.get('sections',[])),'Kapitel geändert')
 assets={r['id']:r for r in neu.get('assets',[])}
 check(all(assets.get(r['id'])==r for r in alt.get('assets',[])),'Bestandsmedium geändert oder entfernt')
 check(all(assets.get(r['id'])==r for r in probe.get('assets',[])),'Prüfmedium abweichend')
 p={t['id']:t for t in probe['fragments']}
 check([b[i] for i in b if i in p]==probe['fragments'],'Abweichung im Prüfbestand')
 neu_bearbeitet=[i for i in b if b[i]!=a.get(i)]
 check(set(neu_bearbeitet)<=p.keys(),'Prüfbestand unvollständig')
 benutzt,extern=abhaengig(probe['fragments'],assets.keys())
 check(benutzt<={u['id'] for u in probe.get('assets',[])},'Benötigte Medien fehlen')
 check(not (assets.keys()-{r['id'] for r in alt.get('assets',[])}-benutzt),'Neues Medium ohne geprüfte Zuordnung')
 return dict(paket=neu['id'],anzahl=len(b),neu=[i for i in b if i not in a],geaendert=[i for i in neu_bearbeitet if i in a],unveraendert=[i for i in b if i not in neu_bearbeitet],stichprobe=[i for i in p if i not in neu_bearbeitet],medien_vorher=len(alt.get('assets',[])),medien_nachher=len(assets),externeMedienInPruefung=extern,hinweis='Nur Vergleich. Einstieg, Übergänge, externe Medien, fachliche und technische Abnahme und Rücklauf zusätzlich belegen.')
def vergleiche(*dateien):
 daten=[Path(f).read_bytes() for f in dateien]
 r=stand(*(json.loads(d) for d in daten))
 r['sha256']={k:hashlib.sha256(d).hexdigest() for k,d in zip(['vorher','jetzt','probe'],daten)}
 return r
if __name__=='__main__':
 a=argparse.ArgumentParser(description=__doc__)
 for k in ('alt','neu','probe','ausgabe'):a.add_argument(k,type=Path)
 x=a.parse_args()
 r=vergleiche(x.alt,x.neu,x.probe)
 with x.ausgabe.open('x') as out:json.dump(r,out,ensure_ascii=False,indent=2)
 print(len(r['neu']),'neu,',len(r['geaendert']),'geändert,',len(r['unveraendert']),'unverändert')
