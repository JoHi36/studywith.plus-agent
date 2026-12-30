"""Geprüfte Metallzentren in Proteinen. Die Winkel werden im Bogenmaß, Abstände in Ångström angegeben."""
from pathlib import Path
from itertools import combinations
import argparse,math,json,unicodedata
from messband import felder,ganz,wort,fordere,laden
from molekuel import zahl,src,elemente
metalle={'Zn':.71,'Mg':.64,'Fe':.67,'Ca':.79,'Co':.69}
radien={**{e:x[1] for e,x in elemente.items()},**metalle}
class Sichtfehler(ValueError):
 """Fachmodell lesbar, Startansicht geometrisch unzureichend."""
def sichtbar(ok,grund):
 if not ok:raise Sichtfehler(grund)
def pruefen(m):
 doppelt=type(m)==dict and 'zweites' in m
 cyano=type(m)==dict and 'cyano'in m
 felder(m,'atome bindungen metall partner orte blick titel kurz ziel beschreibung'+(' zweites' if doppelt else '')+(' cyano'if cyano else ''))
 wort(m['titel'],29);wort(m['kurz'],32);wort(m['beschreibung'],460)
 a=m['atome'];z=ganz(m['metall']);p=m['partner'];c=m['bindungen'];o=m['orte'];b=m['blick']
 fordere(type(a)==list and 4<=len(a)<=60 and 0<=z<len(a),'Ein Ausschnitt mit 4 bis 60 Atomen und einem Metall wird benötigt.')
 paare=[(z,p)]
 if doppelt:
  extra=m['zweites'];felder(extra,'metall partner')
  z2=ganz(extra['metall']);p2=extra['partner']
  fordere(0<=z2<len(a)and z2!=z,'Zwei unterschiedliche Metallatome angeben.')
  paare.append((z2,p2))
 kerne={m0 for m0,_ in paare}
 for i,t in enumerate(a):
  fordere(type(t)==list and len(t)==4 and type(t[0])==str and t[0]in(metalle if i in kerne else elemente),'Alle Metallzentren und nur schwere Atome eintragen.')
  for v in t[1:]:zahl(v,40)
 cb=nb=-1
 if cyano:
  u=m['cyano']
  fordere(not doppelt and a[z][0]=='Co'and type(u)==list and len(u)==2,'CN nur bei einem einzelnen Cobaltzentrum wählen.')
  cb,nb=[ganz(v)for v in u]
  fordere(0<=cb<len(a)and 0<=nb<len(a)and a[cb][0]=='C'and a[nb][0]=='N','C und N des Cyanoliganden angeben.')
 for _,kontakte in paare:
  fordere(type(kontakte)==list and 2<=len(kontakte)<=6 and all(0<=ganz(i)<len(a) and i not in kerne and (a[i][0] in ('N','O','S')or i==cb)for i in kontakte)and len(set(kontakte))==len(kontakte),'Zwei bis sechs verschiedene Kontakte über N, O oder S je Zentrum eintragen.')
 ab=lambda i,j:math.dist(a[i][1:],a[j][1:])
 fordere(all(ab(i,j)>=.98 for i,j in combinations(range(len(a)),2)),'Zu dicht beieinander liegende Atome.')
 for m0,kontakte in paare:
  fordere(all(1.55<=ab(i,m0)<=3.05 for i in kontakte),'Abstand des Metallkontakts unplausibel.')
  fordere(all(i in kerne or i in kontakte or a[i][0]not in ('N','O','S')or ab(i,m0)>2.38 for i in range(len(a))),'Einen sehr nahen Partner prüfen.')
 if cyano:
  fordere(cb in p and nb not in p and 1.77<=ab(z,cb)<=2.17 and 1.07<=ab(cb,nb)<=1.24,'Co–C und C≡N mit zwei eindeutigen Kontaktabständen belegen.')
  winkel=(ab(z,cb)**2+ab(cb,nb)**2-ab(z,nb)**2)/(2*ab(z,cb)*ab(cb,nb))
  fordere(winkel<=-.94,'Der Cyanoligand muss annähernd linear liegen.')
 alle=kerne.union(*(set(v)for _,v in paare))
 if doppelt:
  fordere(2.4<=ab(z,z2)<=6.1 and set(p)&set(p2),'Zwei unterscheidbare Zentren mit gemeinsamem Kontaktatom erforderlich.')
  fordere(len(alle)<=10,'Höchstens zehn getrennt erreichbare Positionen zulässig.')
 fordere(type(c)==list and len(c)<=80,'Zu viele Verbindungen für einen Ausschnitt.')
 graph=[set()for _ in a]
 for e in c:
  fordere(type(e)==list and len(e)==2 and all(0<=ganz(i)<len(a) and i not in kerne for i in e),'Nur zwei Indizes pro Paar eintragen. Das Metall hat eigene Kontakte.')
  i,j=e;fordere(i not in graph[j] and 1.04<=ab(i,j)<=2.24,'Bindung doppelt, zu lang oder zu kurz.')
  graph[i].add(j);graph[j].add(i)
 if cyano:fordere(graph[cb]=={nb} and graph[nb]=={cb},'Die Cyanogruppe braucht eine C≡N-Bindung ohne weitere Nichtmetallbindungen.')
 for m0,kontakte in paare:
  for j in kontakte:graph[m0].add(j);graph[j].add(m0)
 seen={z};rest=[z]
 while rest:
  i=rest.pop();fordere(i in kerne or len(graph[i]-kerne)<=elemente[a[i][0]][0],'Zu viele Nachbarn.')
  for j in graph[i]-seen:seen.add(j);rest.append(j)
 fordere(len(seen)==len(a),'Nicht verbundene Atome im Modellausschnitt.')
 fordere(type(o)==list and len(o)==len(alle),'Alle Zentren und direkten Partner anbieten.')
 for j in o:felder(j,'atom merkmal');ganz(j['atom']);wort(j['merkmal'],13 if doppelt else 24)
 ids=[j['atom'] for j in o]
 fordere(set(ids)==alle and len({unicodedata.normalize('NFC',j['merkmal']).casefold() for j in o})==len(o),'Jedes Ziel braucht eine eigene verständliche Bezeichnung.')
 n=ganz(m['ziel']);fordere(1<=n<=len(o),'Ungültige Lösung.')
 fordere(type(b)==list and len(b)==2,'Zwei Blickwinkel angeben.')
 rx,ry=[zahl(v,math.pi)for v in b]
 ca,sa,cosy,sb=math.cos(rx),math.sin(rx),math.cos(ry),math.sin(ry)
 q=[(cosy*x+sb*(sa*y+ca*w),ca*y-sa*w,-sb*x+cosy*(sa*y+ca*w),radien[e])for e,x,y,w in a]
 def span(j):return max(u[j]+u[3]for u in q)-min(u[j]-u[3]for u in q)
 sk=min(226/span(0),125/span(1))
 for i,j in combinations(ids,2):sichtbar(math.dist(q[i][:2],q[j][:2])*sk>=24,'Metall und Partner müssen einzeln erreichbar sein.')
 for i in ids:
  for j,v in enumerate(q):
   if i!=j and v[2]+.79*v[3]>=q[i][2]+.79*q[i][3]:
    sichtbar((math.dist(q[i][:2],v[:2])-v[3])*sk>=3.5,'Ein aktives Atom ist verdeckt.')
 stoff=dict(atome=a,bindungen=[[i,j,3 if cyano and {i,j}=={cb,nb}else 1]for i,j in c],blick=b)
 daten=dict(stoff=stoff,orte=[dict(**j,abstand=round(ab(j['atom'],z),2))for j in o],metall=z,partner=p,titel=m['titel'],kurz=m['kurz'],beschreibung=m['beschreibung'])
 if doppelt:
  daten['zweites']=dict(metall=z2,partner=p2)
  for t in daten['orte']:
   i=t['atom']
   t['abstand']=round(ab(i,z),2) if i in p else None
   t['abstand2']=round(ab(i,z2),2) if i in p2 else None
 fordere(len(json.dumps(daten,separators=(',',':'),ensure_ascii=True))<7300,'Ausschnitt zu groß.')
 return daten,dict(id='x',label='Markierung',kind='number',min=0,max=len(o),step=1,start=0,expected=n)

def stufe(m,frage,loesung):
 d,reg=pruefen(m);wort(frage,180);wort(loesung,590)
 load=lambda n:(src/n).read_text(encoding='utf-8')
 cfg=json.dumps(d,ensure_ascii=True,separators=(',',':'),allow_nan=False).replace('<',r'\u003c').replace('>',r'\u003e').replace('&',r'\u0026')
 text=load('start.html')+'const cfg='+cfg+';\n'+load('basis.js')+load('kugelbild.js')+load('geste.js')+load('metallort.js')+load('end.js')
 return dict(shell='app',stage='large',play=True,question=frage,inputs=[reg],solution=loesung,app=text)

if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('auftrag',type=Path);p.add_argument('ausgabe',type=Path);a=p.parse_args()
 x=laden(a.auftrag);felder(x,'modell frage loesung');s=stufe(x['modell'],x['frage'],x['loesung'])
 a.ausgabe.mkdir(parents=True,exist_ok=False)
 (a.ausgabe/'Stufe.json').write_text(json.dumps(s,ensure_ascii=False),encoding='utf-8')
