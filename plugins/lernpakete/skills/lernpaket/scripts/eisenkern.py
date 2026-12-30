"""Kubischer [4Fe–4S]-Kern mit einzeln prüfbaren Kontaktatomen. Ausschnitte in Å, Winkel in Radiant."""
from pathlib import Path
from itertools import combinations
import argparse,math,json,unicodedata
from messband import felder,ganz,wort,fordere,laden
from molekuel import zahl,src,elemente
from metallort import radien

def pruefen(m):
 felder(m,'atome bindungen kontakte orte blick titel kurz ziel beschreibung')
 wort(m['titel'],29);wort(m['kurz'],32);wort(m['beschreibung'],460)
 a=m['atome'];c=m['bindungen'];p=m['kontakte'];o=m['orte'];b=m['blick']
 fordere(type(a)==list and 8<=len(a)<=46,'Erst vier Fe und vier Sulfide, danach höchstens 38 weitere Schweratome.')
 for i,t in enumerate(a):
  fordere(type(t)==list and len(t)==4 and type(t[0])==str and (t[0]=='Fe' if i<4 else t[0]=='S' if i<8 else t[0]in ('C','O','N','S')),'Element oder Reihenfolge prüfen.')
  for v in t[1:]:zahl(v,40)
 ab=lambda i,j:math.dist(a[i][1:],a[j][1:])
 fordere(all(ab(i,j)>=.98 for i,j in combinations(range(len(a)),2)),'Zu dicht beieinander liegende Atome.')
 fordere(type(c)==list and 12<=len(c)<=70 and type(p)==list and len(p)<=8,'Ausschnitt eingrenzen und die zwölf inneren Kanten prüfen.')
 graph=[set()for _ in a]
 for e in c:
  fordere(type(e)==list and len(e)==2 and all(0<=ganz(i)<len(a)for i in e),'Nur zwei Indizes pro Paar eintragen.')
  i,j=sorted(e)
  fordere(i<j and i not in graph[j],'Bindung doppelt oder Atom mit sich selbst verknüpft.')
  fordere((i<4<=j<8 and 1.91<=ab(i,j)<=2.65)or (i>=8 and 1.04<=ab(i,j)<=2.24),'Innere Fe-S-Kante oder Bindung im Liganden erwartet.')
  graph[i].add(j);graph[j].add(i)
 for i in range(8):fordere(len(graph[i])==3,'Am Kern müssen drei innere Kanten je Atom zusammentreffen.')
 for i in range(4):
  fordere(all(((j in graph[i])==(ab(i,j)<=2.65)) for j in range(4,8)),'Abstände und innere Kanten stimmen nicht überein.')
  for j in range(i):fordere(len(graph[i]&graph[j])==2 and 2.15<=ab(i,j)<=3.55,'Geometrie des Eisen-Schwefel-Würfels prüfen.')
 for e in p:
  fordere(type(e)==list and len(e)==2 and 0<=ganz(e[0])<4 and 8<=ganz(e[1])<len(a),'Erst Eisenindex, danach Index des äußeren Partners.')
  i,j=e
  fordere(a[j][0]in ('N','O','S')and not any(t<4 for t in graph[j])and 1.55<=ab(i,j)<=3.05,'Ligand doppelt oder Abstand und Element ungeeignet.')
  graph[i].add(j);graph[j].add(i)
 for i in range(4):
  fordere(len(graph[i])<=6 and all(j in graph[i] or a[j][0]=='C' or ab(i,j)>2.38 for j in range(8,len(a))),'Externe Metallkontakte prüfen.')
 seen={0};rest=[0]
 while rest:
  i=rest.pop();fordere(i<8 or len([t for t in graph[i]if t>=8])<=elemente[a[i][0]][0],'Zu viele Nachbarn.')
  for j in graph[i]-seen:seen.add(j);rest.append(j)
 fordere(len(seen)==len(a),'Nicht verbundene Atome im Modellausschnitt.')
 fordere(type(o)==list and 2<=len(o)<=7,'Zwei bis sieben vergleichbare Ziele anbieten.')
 for j in o:felder(j,'atom merkmal');fordere(0<=ganz(j['atom'])<len(a),'Ungültige Atomnummer.');wort(j['merkmal'],20)
 ids=[j['atom'] for j in o]
 z=ids[0]
 alle=set(range(4)) if z<4 else set(range(4,8)) if z<8 else {i for i in range(8,len(a)) if a[i][0]==a[z][0]}
 fordere(set(ids)==alle and len(ids)==len(alle) and len({unicodedata.normalize('NFC',j['merkmal']).casefold() for j in o})==len(o),'Alle Fe, alle vier inneren S oder alle gleichartigen Außenatome anbieten.')
 n=ganz(m['ziel']);fordere(1<=n<=len(o),'Ungültige Lösung.')
 fordere(type(b)==list and len(b)==2,'Zwei Blickwinkel angeben.')
 rx,ry=[zahl(v,math.pi)for v in b]
 ca,sa,cb,sb=math.cos(rx),math.sin(rx),math.cos(ry),math.sin(ry)
 q=[(cb*x+sb*(sa*y+ca*w),ca*y-sa*w,-sb*x+cb*(sa*y+ca*w),radien[e])for e,x,y,w in a]
 def span(j):return max(u[j]+u[3]for u in q)-min(u[j]-u[3]for u in q)
 sk=min(226/span(0),125/span(1))
 for i,j in combinations(ids,2):fordere(math.dist(q[i][:2],q[j][:2])*sk>=24,'Metall und Partner müssen einzeln erreichbar sein.')
 for i in ids:
  for j,v in enumerate(q):
   if i!=j and v[2]+.79*v[3]>=q[i][2]+.79*q[i][3]:
    fordere((math.dist(q[i][:2],v[:2])-v[3])*sk>=3.5,'Ein aktives Atom ist verdeckt.')
 stoff=dict(atome=a,bindungen=[[i,j,1]for i,j in c],blick=b)

 daten=dict(stoff=stoff,orte=o,kontakte=p,titel=m['titel'],kurz=m['kurz'],beschreibung=m['beschreibung'])
 fordere(len(json.dumps(daten,separators=(',',':'),ensure_ascii=True))<7300,'Ausschnitt zu groß.')
 return daten,dict(id='x',label='Markierung',kind='number',min=0,max=len(o),step=1,start=0,expected=n)

def stufe(m,frage,loesung):
 d,reg=pruefen(m);wort(frage,180);wort(loesung,590)
 load=lambda n:(src/n).read_text(encoding='utf-8')
 cfg=json.dumps(d,ensure_ascii=True,separators=(',',':'),allow_nan=False).replace('<',r'\u003c').replace('>',r'\u003e').replace('&',r'\u0026')
 vorlage=load('kugelbild.js');fordere(vorlage.count('Fe:mix(orange,gold,.34)')==1,'Die Farbzuordnung für den Kern erneut am Modell prüfen.')
 # Mehr Helligkeits- und Farbkontrast gegenüber benachbartem gelbem Sulfid. Keine Farbe aus Nutzerdaten übernehmen.
 kern=vorlage.replace('Fe:mix(orange,gold,.34)','Fe:mix(turq,white,.24)')
 text=load('start.html')+'const cfg='+cfg+';\n'+load('basis.js')+kern+load('geste.js')+load('eisenkern.js')+load('end.js')
 return dict(shell='app',stage='large',play=True,question=frage,inputs=[reg],solution=loesung,app=text)

if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('auftrag',type=Path);p.add_argument('ausgabe',type=Path);a=p.parse_args()
 x=laden(a.auftrag);felder(x,'modell frage loesung');s=stufe(x['modell'],x['frage'],x['loesung'])
 a.ausgabe.mkdir(parents=True,exist_ok=False)
 (a.ausgabe/'Stufe.json').write_text(json.dumps(s,ensure_ascii=False),encoding='utf-8')
