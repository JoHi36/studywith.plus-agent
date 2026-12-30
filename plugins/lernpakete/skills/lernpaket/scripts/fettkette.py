"""Leitet die Zählrichtung, Doppelbindungsstellen und E/Z aus einem verifizierten freien Fettsäuremolekül ab."""
import math
from messband import fordere
from stoffcheck import abgleich
from pubchem import lesen

def _richtung(a,b,c,d):
 def diff(a,b):return [x-y for x,y in zip(a,b)]
 def sk(a,b):return sum(x*y for x,y in zip(a,b))
 t=diff(c,b)
 fordere(.98<=math.hypot(*t)<=1.58,'Keine plausible C=C-Länge.')
 def seitlich(v):
  z=sk(v,t)/sk(t,t);u=[x-z*y for x,y in zip(v,t)]
  h=math.hypot(*u)
  fordere(h>=.74,'Bindungsrichtungen sind nicht trennbar.')
  return [x/h for x in u]
 s=sk(seitlich(diff(a,b)),seitlich(diff(d,c)))
 fordere(abs(s)>.95,'Doppelbindung nicht hinreichend planar.')
 return 'Z' if s>0 else 'E'

def _lauf(atome,bindungen):
 graph=[{}for _ in atome]
 for i,j,w in bindungen:
  graph[i][j]=graph[j][i]=w
 el=[q[0]for q in atome]
 fordere(set(el)=={'C','H','O'} and el.count('O')==2 and 4<=el.count('C')<=24,'Nur unverzweigte freie C4- bis C24-Monocarbonsäuren.')
 def nach(i,e):return [j for j in graph[i]if el[j]==e]
 kopf=[i for i,e in enumerate(el)if e=='C'and len(nach(i,'O'))==2]
 fordere(len(kopf)==1,'Kein eindeutiges Carboxyl-C.')
 k=kopf[0]
 oo=sorted(nach(k,'O'),key=graph[k].get)
 fordere([graph[k][i]for i in oo]==[1,2]and len(nach(oo[0],'H'))==1 and len(nach(k,'C'))==1,'Keine freie Carboxylgruppe.')
 reihe=[k];ordnung=[];delta=[];ez=[]
 while True:
  j=reihe[-1];weg=[i for i in nach(j,'C')if len(reihe)==1 or i!=reihe[-2]]
  if not weg:break
  fordere(len(weg)==1 and weg[0]not in reihe,'Verzweigte oder geschlossene Kette.')
  i=weg[0];w=graph[j][i]
  fordere(w in (1,2)and not(w==2 and ordnung[-1:]==[2]),'Nur getrennte C=C und Einfachbindungen.')
  if w==2:delta.append(len(reihe))
  reihe.append(i);ordnung.append(w)
 n=len(reihe)
 fordere(n==el.count('C')and len(nach(reihe[-1],'H'))==3,'Kein endständiges Methyl oder unvollständiger Weg.')
 for j in delta:
  fordere(2<=j<=n-2,'Keine interne C=C.')
  ez.append(_richtung(*[atome[i][1:]for i in reihe[j-2:j+2]]))
 return dict(kette=reihe,sauerstoff=oo,ordnung=ordnung,delta=delta,ez=ez,omega=n-delta[-1]if delta else None)

def fettkette(sdf,eigenschaften,*,cid,sdf_sha256,json_sha256):
 """Gibt SDF-Indizes ab null zurück. Die Lokanten Delta und Omega beginnen bei eins."""
 a=abgleich(sdf,eigenschaften,cid=cid,sdf_sha256=sdf_sha256,json_sha256=json_sha256)
 b=lesen(sdf,cid=cid,sha256=sdf_sha256,formel=a['formel'])
 return dict(**_lauf(b['atome'],b['bindungen']),cid=cid,formel=a['formel'])
