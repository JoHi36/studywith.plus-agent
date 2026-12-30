"""Festgelegte Lernfolge zusammengeführter Ergänzungen vor Übergabe an anbau.bauen."""
from copy import deepcopy

def einsetzen(teil,nach):
 """Ordne neue Aufgaben mit identischem Anker nach Eintrag im geordneten Plan nach.
 Die Folge von Kapiteln und vorhandenen Aufgaben bleibt unangetastet. Nichts ergänzen oder entfernen.
 """
 if type(nach)!=dict or any(type(a)!=str or type(b)!=str or not a or not b for a,b in nach.items()):
  raise ValueError('Ein geordnetes Planobjekt mit neuen und vorhandenen Kennungen angeben.')
 if nach.keys()&set(nach.values()):raise ValueError('Nur an vorhandene Aufgaben anfügen.')
 ziel=deepcopy(teil)
 ids=[f['id']for f in ziel['fragments']]
 byid=dict(zip(ids,ziel['fragments']))
 if len(ids)!=len(byid) or not nach.keys()<=byid.keys():raise ValueError('Leere, doppelte oder fehlende Aufgaben prüfen.')
 ordre={}
 for k,v in nach.items():ordre.setdefault(v,[]).append(k)
 def baum(a):
  for t in a.get('sections',[]):
   if 'fragments'in t:yield t
   yield from baum(t)
 felder=list(baum(ziel))
 if [k for s in felder for k in s['fragments']]!=ids:raise ValueError('Reihenfolge der Eingabe weicht ab.')
 for s in felder:
  reihe=s['fragments']
  for v,kids in ordre.items():
   pl=[i for i,k in enumerate(reihe) if k in nach and nach[k]==v]
   if not pl:continue
   if len(pl)!=len(kids):raise ValueError('Ein gemeinsamer Anker wurde in verschiedenen Kapiteln verwendet.')
   for i,k in zip(pl,kids):reihe[i]=k
 neu=[k for s in felder for k in s['fragments']]
 if sorted(neu)!=sorted(ids) or [k for k in neu if k not in nach]!=[k for k in ids if k not in nach]:
  raise ValueError('Der Plan verändert den Bestand.')
 ziel['fragments']=[byid[k] for k in neu]
 return ziel

def kontrolliere(band,nach):
 """Nach dem Zusammenbau die Folge unmittelbar hinter jedem Anker sekundär bestätigen."""
 ids=[f['id'] for f in band['fragments']]
 pos={k:i for i,k in enumerate(ids)}
 if len(pos)!=len(ids):raise ValueError('Doppelte Kennung im Ergebnis.')
 cursor={}
 for k,v in nach.items():
  if v not in pos or k not in pos or pos[k]!=cursor.get(v,pos[v])+1:raise ValueError('Reihenfolge am Anker '+v+' weicht bei '+k+' ab.')
  cursor[v]=pos[k]
 return len(nach)
