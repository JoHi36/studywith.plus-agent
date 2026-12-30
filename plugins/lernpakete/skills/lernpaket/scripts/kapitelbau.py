"""Nur vollständige, separat belegte Ergänzungen am Ende desselben Bands.
Die Eingaben sind gelesene Paketdaten aus regulären Exporten. Kein Netzwerkzugriff.
Dieses Modul prüft die Zusammenstellung, es bewertet und veröffentlicht keine Aufgaben.
"""
from copy import deepcopy
import json
from hashlib import sha256
from pruefen import validate
from delta import kapitel,abhaengig,index
def fest(ok,h):
 if not ok:raise ValueError(h)
def baum(teile):
 for k in teile:
  yield k
  yield from baum(k.get('sections',[]))
def inhalt(x):
 return json.dumps(x,ensure_ascii=False,sort_keys=True,allow_nan=False,separators=(',',':')).encode('utf-8')
def code(x):
 return sha256(inhalt(x)).hexdigest()
def fortsetzen(basis,gruppen,*,hinweise=()):
 """Erhalte den kompletten Paketkopf. Nur ausdrücklich geprüfte abweichende Textangaben in origin zulassen.
 Das letzte flache Kapitel kann weiterlaufen. Neue Kapitel müssen flach sein. Für Änderungen im Bestand anbau.py verwenden.
 """
 alt=deepcopy(basis);gruppen=list(gruppen);kopf=lambda x:{k:v for k,v in x.items() if k not in ('sections','assets','fragments','origin')}
 def vorbereiten(x):
  validate(x)
  ids=[u['id']for u in x['fragments']]
  fest(ids and ids==[i for c in baum(x['sections'])for i in c.get('fragments',[])],'Die Aufgaben müssen in Kapitelreihenfolge stehen.')
  return ids
 vorher=vorbereiten(alt)
 fest(gruppen and alt['sections'],'Kein vollständiger Ausgangsband oder keine Ergänzung.')
 fest(isinstance(hinweise,(tuple,list,set,frozenset)) and all(isinstance(s,str) and s.strip()for s in hinweise),'Prüfhinweise einzeln angeben.')
 erlaubt=set(hinweise);gelesen=set()
 kap={x['id']for x in baum(alt['sections'])};medien=index(alt.get('assets',[]));bekannt=set(vorher)
 neu=[];start=[];belege=[];herkunft={};alle=[basis,*gruppen]
 for nr,p in enumerate(gruppen,1):
  ids=vorbereiten(p)
  fest(inhalt(kopf(p))==inhalt(kopf(alt)),'Abweichender Paketkopf, Glossar oder gemeinsame Daten.')
  if inhalt(p.get('origin'))!=inhalt(alt.get('origin')):
   hinweis=p.get('origin')
   fest(isinstance(hinweis,str) and hinweis in erlaubt,'Abweichende Herkunftsangabe. Erst Quellen und Rechte prüfen.')
   gelesen.add(hinweis)
  fest(bekannt.isdisjoint(ids),'Kennung bereits im Bestand oder in einer anderen Gruppe.')
  for c in p['sections']:
   fest(c.get('fragments') and 'sections'not in c,'Nur neue flache Kapitel oder Fortsetzung des letzten Blatts.')
   cid=c['id'];letztes=alt['sections'][-1]
   if cid in kap:
    fest(cid==letztes['id'] and 'sections'not in letztes,'Eine bestehende Kapitelposition würde sich ändern.')
    merk=lambda k:{a:v for a,v in k.items()if a!='fragments'}
    fest(inhalt(merk(c))==inhalt(merk(letztes)),'Kapiteldaten weichen ab.')
    letztes['fragments'].extend(c['fragments'])
   else:
    alt['sections'].append(deepcopy(c));kap.add(cid);start.append(cid)
  for m in p.get('assets',[]):
   ident=m['id']
   if ident in medien:fest(inhalt(medien[ident])==inhalt(m),'Medienkennung ist mit anderen Daten, Lizenz oder Beschreibung belegt.')
   else:
    alt.setdefault('assets',[]).append(deepcopy(m));medien[ident]=m
  alt['fragments'].extend(deepcopy(p['fragments']));neu.extend(ids);bekannt.update(ids)
  herkunft.update({i:nr for i in ids})
  belege.append(dict(nr=nr,daten=code(p),aufgaben=ids,herkunft=p.get('origin')))
 fest(gelesen==erlaubt,'Liste der geprüften Herkunftsangaben passt nicht zu den Eingaben.')
 fest(vorbereiten(alt)==vorher+neu,'Aufgabenreihenfolge verändert.')
 pfad=kapitel(alt);alles=index(alt['fragments'])
 for p in alle:
  bilder=index(p.get('assets',[]));pfade=kapitel(p)
  for f in p['fragments']:
   k=f['id']
   fest(inhalt(pfad[k])==inhalt(pfade[k]) and inhalt(alles[k])==inhalt(f),'Kapitelpfad oder Aufgabe verändert.')
   verwendet,extern=abhaengig(f,medien.keys())
   fest(not extern,'Externe Medien gesondert prüfen.')
   fest(all(m in bilder and inhalt(bilder[m])==inhalt(medien[m])for m in verwendet),'Abhängige Medien fehlen in der betreffenden Teilprüfung.')
 return alt,dict(basis=code(basis),ergebnis=code(alt),bestand=len(vorher),neu=neu,neueKapitel=start,gruppen=belege,teilgruppe=herkunft,uebergang=[vorher[-1],*neu],
  grenze='Stabiler Inhaltsvergleich mit sortierten Objektschlüsseln. Kein Datei- oder Spielnachweis. Dateien, Wechsel, Medienrechte und Rücklesen separat prüfen.')
