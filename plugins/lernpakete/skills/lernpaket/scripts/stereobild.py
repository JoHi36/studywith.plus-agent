"""Ein H für ein tetraedrisches C sichtbar machen. Fachlich vorgegebene Prioritäten gegen die kartesische Geometrie prüfen."""
import math
from molekuel import struktur,zahl,reihe
from messband import felder,fordere,ganz

def orientierung(p,q,r,h):
 a,b,c=[[i-j for i,j in zip(v,h)]for v in (p,q,r)]
 return sum(d*(b[(i+1)%3]*c[(i+2)%3]-b[(i+2)%3]*c[(i+1)%3])for i,d in enumerate(a))

def ansicht(stoff,zentren):
 """Drei vorab nach CIP geordnete Schweratomnachbarn, explizites H niedrigster Priorität. Berechnet keine Prioritäten."""
 m=struktur(stoff)
 a=m['atome'];b=m['bindungen'];n=len(a);gesehen=set()
 fordere(type(zentren)==list and 1<=len(zentren)<=min(6,64-n),'Ein bis sechs Zentren angeben, höchstens 64 sichtbare Atome.')
 for s in zentren:
  felder(s,'zentrum folge h lage')
  i=ganz(s['zentrum']);folge=[ganz(j)for j in reihe(s['folge'],3)]
  fordere(0<=i<n and a[i][0]=='C' and i not in gesehen,'Jedes Kohlenstoffzentrum nur einmal auswählen.')
  gesehen.add(i)
  adj=[(y if i==x else x,z)for x,y,z in b if i in (x,y)]
  fordere(len(set(folge))==3 and sorted(adj)==sorted((x,1)for x in folge),'Die Reihenfolge muss die drei einfach gebundenen Nachbarn genau einmal enthalten.')
  h=[zahl(v,90)for v in reihe(s['h'],3)]
  c=a[i][1:]
  fordere(.90<=math.dist(c,h)<=1.18 and all(j==i or math.dist(q[1:],h)>1.21 for j,q in enumerate(a)),'H-Abstand zur Umgebung prüfen.')
  xyz=[a[j][1:]for j in folge]+[h]
  for j,u in enumerate(xyz):
   for v in xyz[:j]:
    cos=sum((p-z)*(q-z)for p,q,z in zip(u,v,c))/(math.dist(u,c)*math.dist(v,c))
    fordere(-.73<cos<.10,'Tetraederwinkel prüfen.')
  d=orientierung(*xyz)
  fordere(type(s['lage'])==str and abs(d)>1 and s['lage']==('S'if d>0 else 'R'),'Prioritäten, Chiralität und Blickrichtung am Zentrum prüfen.')
  b.append([i,len(a),1]);a.append(['H',*h])
 return m
