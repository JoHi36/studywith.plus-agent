"""Exakt gleiche Medien bei mehreren Aufgaben sicher wiederverwenden.
Jede freigegebene zweite Kennung wird protokolliert. Keine Aussage allein anhand von Dateinamen.
"""
import base64, json, hashlib
from copy import deepcopy
from collections import Counter

def exakt(a):
 if type(a)!=dict or any(type(a.get(f))!=str or not a[f] for f in ('id','type','data','alt')):
  raise ValueError('Unvollständige Medienangabe')
 body=base64.b64decode(a['data'],validate=True)
 if not body:raise ValueError('Leeres Medium')
 meta=json.dumps({k:v for k,v in a.items() if k not in ('id','data')},ensure_ascii=False,allow_nan=False,sort_keys=True)
 return (hashlib.sha256(body).hexdigest(),meta)

def _register(liste):
 if type(liste)!=list:raise ValueError('Medienliste fehlt')
 ans={}
 for a in liste:
  signatur=exakt(a)
  if a['id'] in ans:raise ValueError('Doppelte Medienkennung')
  ans[a['id']]=signatur
 return ans

def _verweise(x,paare,z):
 if type(x)==list:
  for a in x:_verweise(a,paare,z)
 if type(x)!=dict:return
 def setze(obj,key):
  a=obj.get(key)
  if type(a)==str:
   z[a]+=1
   if a in paare:obj[key]=paare[a]
 setze(x,'asset')
 if x.get('shell')=='app' and type(x.get('assets'))==dict:
  for key in x['assets']:setze(x['assets'],key)
 for a in x.values():_verweise(a,paare,z)

def vorbereiten(soll,ist):
 """Nur bei belegter Zusammenfassung auf dieselbe erhaltene Kennung.
 Der unveränderte vollständige Vergleich muss anschließend noch durchgeführt werden.
 """
 links=_register(soll.get('assets',[]));rechts=_register(ist.get('assets',[]))
 mehrere={};n=Counter(links.values());m=Counter(rechts.values())
 if set(n)!=set(m):raise ValueError('Bild, Alt-Text oder Quellenangabe verändert')
 for d in n:
  if n[d]==m[d]:continue
  if n[d]<2 or m[d]!=1:raise ValueError('Anzahl der Medien uneindeutig')
  ziel=next(k for k in rechts if rechts[k]==d)
  if links.get(ziel)!=d:raise ValueError('Kein eindeutiges erhaltenes Bild')
  for key,v in links.items():
   if v==d and key!=ziel:
    if key in rechts:raise ValueError('Andere Verwendung der zweiten Kennung')
    mehrere[key]=ziel
 if not mehrere:return soll,{}
 f=deepcopy(soll)
 f['assets']=[x for x in f['assets'] if x['id'] not in mehrere]
 vor=Counter();_verweise(f['fragments'],mehrere,vor)
 if not all(vor[k] for k in set(mehrere)|set(mehrere.values())):raise ValueError('Verweise auf die Bilder fehlen')
 return f,{a:dict(ziel=b,sha256=links[a][0],verweise=vor[a],bestehend=vor[b]) for a,b in mehrere.items()}

def vergleichen(soll,ist,streng):
 if len(soll.get('assets',[]))==len(ist.get('assets',[])):return streng(soll,ist)
 gleich,beleg=vorbereiten(soll,ist)
 ergebnis=streng(gleich,ist)
 for a,t in beleg.items():
  b=t['ziel']
  if a in ergebnis['medien'] or ergebnis['medien'].get(b)!=b:raise ValueError('Unklare Medienzuordnung')
  ergebnis['medien'][a]=b
 if beleg:ergebnis['mehrfachVerwendet']=beleg
 return ergebnis

def vorbereiten_vor_pruefung(alt,teil):
 """Beim Entwurf neuer Aufgaben einen eindeutigen Bestandsbezug vor der Abnahme einsetzen.
 Vorgegebene Kennungen des Bestands bleiben unverändert. Kein Austausch allein wegen ähnlicher Metadaten.
 """
 bestand=_register(alt.get('assets',[]));neu=_register(teil.get('assets',[]))
 ziel={};gruppen={};zu={}
 for k,p in bestand.items():gruppen.setdefault(p[0],[]).append(k)
 for obj in teil.get('assets',[]):
  k=obj['id'];d=neu[k];treffer=gruppen.get(d[0],[])
  if k in bestand:
   if d!=bestand[k]:
    a=next(x for x in alt['assets']if x['id']==k)
    if 'credit' in a or not alt.get('origin') or exakt(dict(a,credit=alt['origin']))!=d:
     raise ValueError('Bekannte Medienkennung mit geändertem Inhalt')
   ziel[k]=obj
  elif not treffer:
   ziel[k]=obj;gruppen[d[0]]=[k]
  else:
   if len(treffer)!=1:raise ValueError('Keine eindeutige Medienkennung vorhanden')
   basis=treffer[0]
   if d!=bestand.get(basis,neu.get(basis)):raise ValueError('Gleiche Bilddaten mit abweichenden Metadaten')
   zu[k]=basis;ziel[basis]=dict(obj,id=basis)
 if not zu:return deepcopy(teil),{}
 frei=deepcopy(teil);vor=Counter()
 frei['assets']=deepcopy(list(ziel.values()))
 _verweise(frei['fragments'],zu,vor)
 if not all(vor[k]for k in zu):raise ValueError('Ein ersetztes Bild hat keinen Aufgabenbezug')
 return frei,{k:dict(ziel=t,sha256=neu[k][0],verweise=vor[k]) for k,t in zu.items()}
