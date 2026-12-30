"""Aus benannten Bildstellen kleine Aufgaben für die native Wortzuordnung erzeugen."""
from zielpunkte import ordnen
import unicodedata

def text(t,maxi=40):
 if not isinstance(t,str) or not t.strip() or len(t)>maxi or any(c in '<>' or unicodedata.category(c) in ('Cf','Cc','Cs') for c in t):
  raise ValueError('Kurzen Klartext ohne Auszeichnung angeben')
 return unicodedata.normalize('NFC',t.strip())

def stufe(felder,frage,auswahl):
 """felder sind Prozentkoordinaten wie in targets. auswahl bildet den Namen auf das sichtbare Wort ab."""
 if not isinstance(felder,list) or not 2<=len(felder)<=60:raise ValueError('Bildfelder prüfen')
 if not isinstance(auswahl,dict) or not 2<=len(auswahl)<=4:raise ValueError('Zwei bis vier Wörter wählen')
 nach_name={}
 for v in felder:
  if not isinstance(v,dict) or v.keys()!={'x','y','w','h','name'}:raise ValueError('Unbekanntes Feld')
  name=text(v['name'],128)
  if name.casefold() in nach_name:raise ValueError('Mehrdeutige Beschriftung')
  nach_name[name.casefold()]={**v,'name':name}
 ordnen(dict(shell='select',point=True,targets=list(nach_name.values())))
 ziele=[];kurz=set()
 for alt,neu in auswahl.items():
  key=text(alt,128).casefold();wort=text(neu)
  if key not in nach_name or wort.casefold() in kurz:raise ValueError('Bildbegriff fehlt oder wurde doppelt gewählt')
  ziele.append({**nach_name.pop(key),'name':wort})
  kurz.add(wort.casefold())
 return dict(shell='select',question=text(frage,180),targets=ziele)
