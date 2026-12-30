"""Drei drehbare Moleküle aus geprüften Schweratomkoordinaten in Ångström. Keine fremden Bibliotheken im Player."""
import argparse,json,math,unicodedata
from pathlib import Path
from itertools import combinations
from messband import wort,ganz,felder,fordere,laden
src=Path(__file__).resolve().with_name('szene')
# Symbol, Obergrenze für Bindungsordnungen im Modell, Darstellungsradius, Gewicht für eine freie Startansicht
elemente={'C':(4,.45,1),'O':(2,.54,1.6),'N':(4,.54,1.6),'I':(1,.77,3),'P':(5,.57,1.6),'S':(6,.59,1.6)}

def zahl(x,grenze):
 fordere(type(x) in (float,int) and -grenze<=x<=grenze and math.isfinite(x),'Koordinate oder Winkel außerhalb der Grenzen.')
 return float(x)

def reihe(a,n):
 fordere(type(a)==list and len(a)==n,'Liste mit '+str(n)+' Einträgen erwartet.')
 return a

def start(atome):
 # Dieselben rechtshändigen Drehungen wie im Player. Gedränge vor allem an Heteroatomen vermeiden.
 punkte=[(x,y,z,*elemente[e][1:]) for e,x,y,z in atome]
 paare=[(i,j,(r+s),g*h) for i,(*_,r,g) in enumerate(punkte) for j,(*_,s,h) in enumerate(punkte[:i])]
 def kosten(a,b):
  ca,sa,cb,sb=math.cos(a),math.sin(a),math.cos(b),math.sin(b)
  p=[(cb*x+sb*(sa*y+ca*z),ca*y-sa*z,r)for x,y,z,r,g in punkte]
  preis=.035*(max(y+r for x,y,r in p)-min(y-r for x,y,r in p))+.02*abs(b)
  for i,j,r,w in paare:
   dx=p[i][0]-p[j][0];dy=p[i][1]-p[j][1];dd=dx*dx+dy*dy
   if dd<1.4884*r*r:preis+=w*(1.22-math.sqrt(dd)/r)**2
  return preis
 a,b=min(((i/10,j/10) for i in range(-15,16) for j in range(-5,6)),key=lambda ab:kosten(*ab))
 return list(min(((round(a+i/50,2),round(b+j/50,2)) for i in range(-4,5) for j in range(-4,5)),key=lambda ab:kosten(*ab)))

def struktur(s):
 felder(s,'atome bindungen beschreibung blick')
 wort(s['beschreibung'],210)
 a=s['atome'];b=s['bindungen']
 fordere(type(a)==list and 3<=len(a)<=64,'3 bis 64 Schweratome angeben.')
 fordere(type(b)==list and len(a)-1<=len(b)<=80,'Unpassende Zahl an Bindungen.')
 obj=[]
 for atom in a:
  e,x,y,z=reihe(atom,4)
  fordere(type(e)==str and e in elemente,'Nur C, O, N, I, P und S sind als Schweratome vorgesehen.')
  obj.append([e,zahl(x,90),zahl(y,90),zahl(z,90)])
 abstand=lambda i,j:math.dist(obj[i][1:],obj[j][1:])
 fordere(all(abstand(i,j)>=.65 for i,j in combinations(range(len(a)),2)),'Fast deckungsgleiche Atompositionen.')
 nachbarn=[{} for _ in a];bindungen=[]
 for bond in b:
  i,j,z=map(ganz,reihe(bond,3))
  fordere(0<=i<len(a) and 0<=j<len(a) and i!=j and j not in nachbarn[i] and 1<=z<=3,'Doppelte, ungültige oder unbekannte Bindung.')
  fordere(.9<=abstand(i,j)<=2.65,'Bindungslänge prüfen. Das Modell erwartet Ångström.')
  nachbarn[i][j]=nachbarn[j][i]=z
  bindungen.append([i,j,z])
 fordere(all(0<sum(n.values())<=elemente[obj[i][0]][0] for i,n in enumerate(nachbarn)),'Bindungsordnungen am Atom prüfen.')
 gesehen={0};offen=[0]
 while offen:
  for j in nachbarn[offen.pop()]:
   if j not in gesehen:gesehen.add(j);offen.append(j)
 fordere(len(gesehen)==len(obj),'Das Molekül muss zusammenhängend sein.')
 blick=s['blick']
 if blick is not None:
  x,y=reihe(blick,2);blick=[zahl(x,math.pi),zahl(y,.92)]
 return dict(atome=obj,bindungen=bindungen,beschreibung=s['beschreibung'],blick=blick)

def pruefen(m):
 nah=type(m)==dict and 'nahblick' in m
 hilfe=type(m)==dict and 'merkmal' in m
 felder(m,'stoffe ziel kurz'+(' nahblick' if nah else '')+(' merkmal' if hilfe else ''))
 if hilfe:fordere(type(m['merkmal'])==str and m['merkmal'] in ('methyl','cc-doppel'),'Nur Methylgruppen oder C=C-Bindungen wählen.')
 if nah:fordere(type(m['nahblick'])==bool,'Nahblick als Wahrheitswert angeben.')
 q=ganz(m['ziel']);fordere(1<=q<=3,'Eine der drei Strukturen auswählen.')
 wort(m['kurz'],29)
 stoffe=[struktur(s) for s in reihe(m['stoffe'],3)]
 formen={tuple(sorted(tuple(x) for x in s['atome'])) for s in stoffe}
 namen={unicodedata.normalize('NFC',' '.join(s['beschreibung'].split())).casefold() for s in stoffe}
 fordere(len(formen)==3 and len(namen)==3,'Drei unterscheidbare Modelle und Bildbeschreibungen angeben.')
 farben={a[0] for s in stoffe for a in s['atome']}
 fordere(len(farben)<=4,'Höchstens vier verschiedene Elemente je Vergleich, damit die Legende lesbar bleibt.')
 for s in stoffe:
  if s['blick'] is None:s['blick']=start(s['atome'])
 daten=dict(stoffe=stoffe,elemente=[k for k in elemente if k in farben],kurz=m['kurz'])
 if nah and m['nahblick']:daten['nahblick']=True
 if hilfe:
  fordere('C' in farben and len(farben)<=3,'Mit Strukturhilfe sind ein bis drei Elemente einschließlich C möglich.')
  daten['merkmal']=m['merkmal']
  for s in stoffe:
   c={i for i,a in enumerate(s['atome']) if a[0]=='C'}
   if m['merkmal']=='methyl':
    s['akzent']=sorted(i for i in c if sum(w for a,b,w in s['bindungen'] if i in (a,b))==1)
   else:
    s['akzent']=sorted({i for a,b,w in s['bindungen'] if a in c and b in c and w==2 for i in (a,b)})
  fordere(sum(bool(s['akzent'])for s in stoffe)>=2,'Das Merkmal soll mindestens zwei Modelle vergleichbar machen.')
 fordere(len(json.dumps(daten,separators=(',',':'),ensure_ascii=True))<16384,'Zu viele Koordinaten oder Nachkommastellen.')
 return daten,dict(id='x',label='Struktur',kind='number',min=0,max=3,step=1,start=0,expected=q)

def stufe(m,frage,loesung):
 d,reg=pruefen(m);wort(frage,180);wort(loesung,590)
 load=lambda n:(src/n).read_text(encoding='utf-8')
 cfg=json.dumps(d,ensure_ascii=True,separators=(',',':'),allow_nan=False).replace('<',r'\u003c').replace('>',r'\u003e').replace('&',r'\u0026')
 text=load('start.html')+'const cfg='+cfg+';\n'+load('basis.js')+load('kugelbild.js')+load('molekuel.js')+load('end.js')
 return dict(shell='app',stage='large',play=True,question=frage,inputs=[reg],solution=loesung,app=text)

if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('auftrag',type=Path);p.add_argument('ausgabe',type=Path);a=p.parse_args()
 x=laden(a.auftrag);felder(x,'modell frage loesung');s=stufe(x['modell'],x['frage'],x['loesung'])
 a.ausgabe.mkdir(parents=True,exist_ok=False)
 (a.ausgabe/'Stufe.json').write_text(json.dumps(s,ensure_ascii=False),encoding='utf-8')
