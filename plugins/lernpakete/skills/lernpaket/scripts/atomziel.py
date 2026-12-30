"""Eine Gruppe gleichartiger Atome direkt im drehbaren Molekül untersuchen. Modelle enthalten nur Daten."""
import argparse,json,math,unicodedata
from pathlib import Path
from itertools import combinations
from messband import wort,ganz,felder,fordere,laden
from molekuel import struktur,elemente,src

def befund(stoff,ids,a,b):
 ca,sa,cb,sb=math.cos(a),math.sin(a),math.cos(b),math.sin(b)
 p=[(cb*x+sb*(sa*y+ca*z),ca*y-sa*z,-sb*x+cb*(sa*y+ca*z),elemente[e][1])for e,x,y,z in stoff['atome']]
 def spanne(i):return max(t[i]+t[3] for t in p)-min(t[i]-t[3] for t in p)
 groesse=min(226/spanne(0),100/spanne(1))
 weg=min(math.dist(p[i][:2],p[j][:2])for i,j in combinations(ids,2))*groesse
 # Verdeckung beim erstmaligen Öffnen auch an den dem Betrachter zugewandten Atomen prüfen.
 frei=min(((math.dist(p[i][:2],t[:2])-t[3])*groesse for i in ids for j,t in enumerate(p) if i!=j and t[2]+t[3]*.79>=p[i][2]+p[i][3]*.79),default=100)
 return weg,frei,groesse
def kamera(stoff,ids):
 def rang(t):
  abstand,frei,s=befund(stoff,ids,*t)
  ok=abstand>=29 and frei>=3.5
  a,b=t;ca,sa,cb,sb=math.cos(a),math.sin(a),math.cos(b),math.sin(b)
  p=[(cb*x+sb*(sa*y+ca*z),ca*y-sa*z,elemente[e][1])for e,x,y,z in stoff['atome']]
  # Ein sichtbarer Zielpunkt genügt nicht, wenn zugleich das Ringgerüst in einer Kantenansicht verschwindet.
  verlust=0
  for i,(x,y,r) in enumerate(p):
   for j,(u,v,d)in enumerate(p[:i]):
    trennung=math.hypot(u-x,v-y)/(r+d)
    if trennung<1.46:verlust+=min(2,2 if i in ids or j in ids else 1)*(1.46-trennung)**2
  return (ok,min(43,abstand)*.12+min(9,frei)*.07+.08*min(25,s)-verlust*1.72)
 a,b=max(((i*.1,j*.1) for i in range(-31,32)for j in range(-9,10)),key=rang)
 return list(max(((round(a+i/50,2),round(b+j/50,2))for i in range(-2,3)for j in range(-2,3) if abs(b+j/50)<=.92 and abs(a+i/50)<=math.pi),key=rang))

def pruefen(m):
 kette=type(m)==dict and 'kette' in m
 mitH=type(m)==dict and 'cH' in m
 felder(m,'stoff orte titel ziel kurz'+(' kette' if kette else '')+(' cH' if mitH else ''))
 if kette:fordere(m['kette'] is True,'Für eine geordnete Kette muss kette auf true stehen.')
 s=struktur(m['stoff'])
 o=m['orte'];fordere(type(o)==list and 2<=len(o)<=(8 if kette else 9),'Zwei bis neun Stellen wählen. Für eine unverzweigte Kette höchstens acht.')
 wort(m['titel'],26);wort(m['kurz'],32)
 for z in o:
  felder(z,'atom merkmal')
  fordere(0<=ganz(z['atom'])<len(s['atome']),'Atomindex außerhalb des Moleküls.')
  wort(z['merkmal'],32)
 ids=[z['atom'] for z in o]
 namen={unicodedata.normalize('NFC',' '.join(z['merkmal'].split())).casefold() for z in o}
 fordere(len(set(ids))==len(o)==len(namen),'Auf unterscheidbare Atome und Merkmale achten.')
 element=s['atome'][ids[0]][0]
 fordere(set(ids)=={i for i,t in enumerate(s['atome']) if t[0]==element},'Alle Atome genau eines Elements aufführen.')
 if not kette and len(ids)>6:
  graph={i:set()for i in ids}
  for i,j,z in s['bindungen']:
   if i in graph and j in graph:
    graph[i].add(j);graph[j].add(i)
  besucht={ids[0]}
  for _ in ids:besucht.update(set().union(*(graph[i]for i in besucht)))
  pfad=len(besucht)==len(ids)and sorted(map(len,graph.values()))==[1,1]+[2]*(len(ids)-2)
  fordere(not pfad,'Für offene Ketten ab sieben Stellen die Zählrichtung mit kette angeben. Maximal acht Kettenpositionen.')
 if kette:
  verbunden={tuple(sorted((i,j)))for i,j,z in s['bindungen'] if i in ids and j in ids}
  erwartet={tuple(sorted(e)) for e in zip(ids,ids[1:])}
  fordere(verbunden==erwartet,'Die gewählten Atome müssen in Reihenfolge einer offenen unverzweigten Kette stehen.')
 n=ganz(m['ziel']);fordere(1<=n<=len(o),'Lösung ist eine Position in der Liste, ab eins.')
 if s['blick'] is None:s['blick']=kamera(s,ids)
 abstand,frei,g=befund(s,ids,*s['blick'])
 fordere(abstand>=29 and frei>=3.5,'Wählbare Atome liegen anfangs zu dicht oder verdeckt. Ansicht oder Aufgabe ändern.')
 daten=dict(stoff=s,orte=o,titel=m['titel'],element=element,kurz=m['kurz'])
 if kette:daten['kette']=True
 if mitH:
  from cwahl import gruppen
  daten['cH']=gruppen(daten,m['cH'],n)
 fordere(len(json.dumps(daten,separators=(',',':'),ensure_ascii=True))<6800,'Zu viele Koordinaten oder Nachkommastellen.')
 return daten,dict(id='x',label='Markierung',kind='number',min=0,max=len(o),step=1,start=0,expected=n)

def stufe(m,frage,loesung):
 d,reg=pruefen(m);wort(frage,180);wort(loesung,590)
 load=lambda n:(src/n).read_text(encoding='utf-8')
 cfg=json.dumps(d,ensure_ascii=True,separators=(',',':'),allow_nan=False).replace('<',r'\u003c').replace('>',r'\u003e').replace('&',r'\u0026')
 szene=load('atomziel.js')
 if not d.get('kette'):
  folge='if(cfg.kette&&loesung)folgeA(ort,loesung);'
  fordere(szene.count(folge)==1,'Prüfe die Bindung der Kettennummerierung.')
  szene=szene.replace(folge,'')
 text=load('start.html')+'const cfg='+cfg+';\n'+load('basis.js')+load('kugelbild.js')+szene+(load('atomfolge.js') if d.get('kette') else '')+load('end.js')
 return dict(shell='app',stage='large',play=True,question=frage,inputs=[reg],solution=loesung,app=text)

if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('auftrag',type=Path);p.add_argument('ausgabe',type=Path);a=p.parse_args()
 x=laden(a.auftrag);felder(x,'modell frage loesung');s=stufe(x['modell'],x['frage'],x['loesung'])
 a.ausgabe.mkdir(parents=True,exist_ok=False)
 (a.ausgabe/'Stufe.json').write_text(json.dumps(s,ensure_ascii=False),encoding='utf-8')
