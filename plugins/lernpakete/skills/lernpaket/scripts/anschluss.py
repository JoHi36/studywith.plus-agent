"""Vor dem Umbau einer Gruppe die direkt angrenzenden unveränderten Einstiege prüfen."""
import argparse,hashlib,json
from pathlib import Path
from grundblick import messen,read
def rand(paket,geplant):
 frag=paket['fragments']
 ereignisse=[x['id'] for x in frag]
 index={x['id']:x for x in frag}
 if len(index)!=len(frag) or not ereignisse or not all(type(k)==str and k for k in ereignisse):
  raise ValueError('Eindeutige Aufgabenkennungen im Bestand erforderlich.')
 if not isinstance(geplant,(list,tuple)) or not geplant or not all(type(k)==str and k in index for k in geplant) or len(geplant)!=len(set(geplant)):
  raise ValueError('Eine oder mehrere bekannte Kennungen genau einmal angeben.')
 def reihe(kapitel):
  for k in kapitel:
   yield from k.get('fragments',[])
   yield from reihe(k.get('sections',[]))
 s=list(reihe(paket.get('sections',[])))or ereignisse
 if len(s)!=len(index) or set(s)!=set(index):raise ValueError('Kapitel und Aufgaben widersprechen sich.')
 gruppe=set(geplant)
 anfang=set();ende=set()
 for folge in [s,ereignisse]:
  for a,b in zip(folge,folge[1:]):
   if a in gruppe and b not in gruppe:ende.add(b)
   if b in gruppe and a not in gruppe:anfang.add(a)
 art=lambda t:'modell' if t['shell']=='app'else 'formel'if t.get('formula')else 'fest'
 return [dict(id=k,art=art(index[k]),davor=k in anfang,danach=k in ende)for k in s if k in anfang|ende]
def auswerten(orte,r):
 soll={o['id']for o in orte if o['art']=='fest'}
 if not r['vollzaehlig'] or r['seitenfehler'] or {t['id']for t in r['stufen']if t['stufe']==1}!=soll:
  raise ValueError('Unvollständige Sichtung oder Seitenfehler.')
 fehler=[(t['id'],t['stufe']) for t in r['stufen'] if 'fehler' in t]
 if fehler!=[tuple(t)for t in r['befunde']]:raise ValueError('Widersprüchliche Sichtung.')
 return dict(nachbarn=orte,problemBeimEinstieg=[i for i,n in fehler if n==1],weitereBefunde=[t for t in fehler if t[1]>1],imWechselPruefen=[o['id']for o in orte if o['art']!='fest'],freigabe=False)
def pruefe(pfad,vorlage,ziel,geplant):
 sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
 paket,spieler=sha(pfad),sha(vorlage)
 orte=rand(read(pfad),geplant)
 r=messen(pfad,vorlage,ziel,ids=[o['id']for o in orte if o['art']=='fest'])
 if paket!=r['sha256']or spieler!=r['vorlage']or paket!=sha(pfad)or spieler!=sha(vorlage):
  raise ValueError('Dateien während der Sichtung verändert.')
 erg=auswerten(orte,r)
 erg.update(paket=paket,vorlage=spieler,geplant=geplant)
 (ziel/'Anschluss.json').write_text(json.dumps(erg,ensure_ascii=False,indent=2))
 return erg
if __name__=='__main__':
 a=argparse.ArgumentParser(description=__doc__)
 for name in ['bestand','vorlage','ziel']:a.add_argument(name,type=Path)
 a.add_argument('--ids',nargs='+',required=True)
 x=a.parse_args();d=pruefe(x.bestand,x.vorlage,x.ziel,x.ids)
 print('Einstiege mit Befund',d['problemBeimEinstieg'],'Weitere Stufen',d['weitereBefunde'],'Modelle und Formeln im Wechsel prüfen',d['imWechselPruefen'])
 if d['problemBeimEinstieg']:raise SystemExit(1)
