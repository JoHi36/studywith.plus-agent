"""Zusammenhängende Teile einer Struktur antippen und maßstäblich vergrößern. Nur Modellwerte entgegennehmen."""
from pathlib import Path
import math,json,unicodedata,argparse
from messband import wort,felder,ganz,fordere,laden
from molekuel import struktur,elemente,src

def ziele(m):
 s=m['stoff'];rx,ry=s['blick'];a=math.cos(rx);b=math.sin(rx);c=math.cos(ry);d=math.sin(ry)
 p=[(x*c+(z*a+y*b)*d,y*a-z*b,(z*a+y*b)*c-x*d,elemente[e][1])for e,x,y,z in s['atome']]
 def spanne(k):return max(v[k]+v[3]for v in p)-min(v[k]-v[3]for v in p)
 scale=min(235/spanne(0),92/spanne(1))
 z=[]
 for g in m['gruppen']:
  anker=[]
  for j in g['atome']:
   r=p[j]
   if any(i!=j and t[2]+t[3]*.79>r[2]+r[3]*.79 and math.dist(t[:2],r[:2])<=t[3]*.9 for i,t in enumerate(p)):continue
   abstand=min(math.dist(r[:2],v[:2])for i,v in enumerate(p)if i not in g['atome'])*scale
   if abstand>=36:anker.append((j,round(abstand,2)))
  z.append(anker)
 return z

def pruefen(m):
 felder(m,'stoff gruppen titel ziel kurz')
 s=struktur(m['stoff'])
 fordere(s['blick']is not None,'Startansicht mit beiden Winkeln angeben.')
 g=m['gruppen']
 fordere(type(g)==list and 2<=len(g)<=6,'Zwei bis sechs Bausteine wählen.')
 z=ganz(m['ziel']);fordere(1<=z<=len(g),'Unbekannte Gruppe.')
 wort(m['titel'],29);wort(m['kurz'],33)
 besucht=set();namen=set()
 for e in g:
  felder(e,'atome merkmal');wort(e['merkmal'],55)
  t=unicodedata.normalize('NFC',' '.join(e['merkmal'].split())).casefold()
  fordere(t not in namen,'Eindeutige Beschreibungen angeben.')
  namen.add(t)
  v=e['atome']
  fordere(type(v)==list and 2<=len(v)<=40,'Jeder Baustein benötigt zwei bis vierzig Atome.')
  fordere(all(0<=ganz(i)<len(s['atome'])for i in v),'Atom außerhalb der Struktur.')
  fordere(not besucht.intersection(v)and len(set(v))==len(v),'Ein Atom darf nur einmal in einer Gruppe stehen.')
  besucht.update(v);direkt={v[0]}
  while True:
   vorher=len(direkt)
   for i,j,h in s['bindungen']:
    if i in v and j in v and (i in direkt or j in direkt):direkt.update([i,j])
   if len(direkt)==vorher:break
  fordere(direkt==set(v),'Jeder Baustein muss zusammenhängen.')
 fordere(besucht==set(range(len(s['atome']))),'Alle Atome genau einmal zuordnen.')
 d=dict(stoff=s,gruppen=g,titel=m['titel'],kurz=m['kurz'])
 fordere(all(ziele(d)),'Die Startansicht braucht in jeder Gruppe ein frei sichtbares Atom mit mindestens 36 px Abstand zur nächsten Gruppe.')
 fordere(len(json.dumps(d,ensure_ascii=True,separators=(',',':')))<7200,'Zu viele Koordinaten oder Nachkommastellen.')
 return d,dict(id='x',label='Baustein',kind='number',min=0,max=len(g),step=1,start=0,expected=z)

def stufe(m,frage,loesung):
 d,r=pruefen(m);wort(frage,145);wort(loesung,590)
 load=lambda t:(src/t).read_text(encoding='utf-8')
 cfg=json.dumps(d,ensure_ascii=True,separators=(',',':'),allow_nan=False).replace('<',r'\u003c').replace('>',r'\u003e').replace('&',r'\u0026')
 text=load('start.html')+'const cfg='+cfg+';\n'+load('basis.js')+load('kugelbild.js')+load('baugruppe.js')+load('end.js')
 return dict(shell='app',stage='large',play=True,question=frage,inputs=[r],solution=loesung,app=text)

if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('auftrag',type=Path);p.add_argument('ausgabe',type=Path);a=p.parse_args()
 x=laden(a.auftrag);felder(x,'modell frage loesung');s=stufe(x['modell'],x['frage'],x['loesung'])
 a.ausgabe.mkdir(parents=True,exist_ok=False)
 (a.ausgabe/'Stufe.json').write_text(json.dumps(s,ensure_ascii=False),encoding='utf-8')
