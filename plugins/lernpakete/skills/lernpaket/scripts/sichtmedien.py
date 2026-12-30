"""Nur private Voransichten verkleinern. Die Auslieferung wird immer mit allen Medien geprüft."""
from delta import abhaengig
from copy import deepcopy
from hashlib import sha256
import json,re
def voransicht(bilder,stufen,behalten=False):
 if not isinstance(bilder,list) or not isinstance(stufen,list) or not stufen:raise ValueError('Medienliste und mindestens eine vollständige Aufgabe angeben')
 if not all(isinstance(z,dict) and isinstance(z.get('id'),str) and z['id'].strip() and isinstance(z.get('data'),str) and z['data'] and z['data'].isascii() for z in bilder):
  raise ValueError('Lokale Bilddaten prüfen')
 ids={z['id'] for z in bilder}
 if len(ids)!=len(bilder):raise ValueError('Doppelte Medienkennung')
 if not all(isinstance(s,dict) and s.get('shell') for s in stufen):raise ValueError('Unvollständige Aufgabe')
 referenzen,extern=abhaengig(stufen,ids)
 gruende=set()
 if extern:gruende.add('externer Verweis')
 if behalten:gruende.add('vollständiger Vergleich')
 def lokal(v):
  if not isinstance(v,str) or not v.strip() or v not in ids:raise ValueError('Bild in der Voransicht fehlt')
  referenzen.add(v)
 def visit(t):
  if isinstance(t,dict):
   if 'asset' in t:lokal(t['asset'])
   if 'assets' in t:
    a=t['assets']
    if not isinstance(a,dict):gruende.add('weitere Medienstruktur')
    else:
     for u in a.values():
      if isinstance(u,str):lokal(u)
      else:gruende.add('weitere Medienstruktur')
   if set(t).intersection({'medium','media','sources','file','urlData','assetId','assetIds'}):gruende.add('zusätzlicher Verweis')
   if isinstance(t.get('app'),str) and re.search(r'plus\s*\.\s*(?:asset|image|media|medium)\b',t['app']) and not t.get('assets'):
    gruende.add('fehlende Zuordnung im Modell')
   for k,v in t.items():visit(v)
  elif isinstance(t,list):
   for j in t:visit(j)
 visit(stufen)
 # Die aktuelle Abbildung ist ein abgeschlossenes Medium. Keine Folgeabhängigkeiten abschneiden.
 if any(set(z).intersection({'asset','assets','medium','media','sources','assetId','assetIds'}) for z in bilder):gruende.add('verknüpfte Medien')
 if gruende:referenzen=ids
 auswahl=[deepcopy(z) for z in bilder if z['id'] in referenzen]
 def summ(a):return sum(len(i['data']) for i in a)
 daten={e['id']:sha256(e['data'].encode('ascii')).hexdigest() for e in auswahl}
 return auswahl,dict(freigabe=False,vorher=len(bilder),nachher=len(auswahl),zeichenVorher=summ(bilder),zeichenNachher=summ(auswahl),beibehalten=sorted(gruende),sha256Base64=daten,aufgaben=sha256(json.dumps(stufen,ensure_ascii=False,separators=(',',':'),sort_keys=True).encode()).hexdigest())
