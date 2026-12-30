"""Vergleicht eine neutrale Skelettformel mit einem explizit hydrierten SDF. Liefert keine Stereozuordnung."""
from collections import Counter
import geruest,pubchem
from messband import fordere

def _suche(a,b,art,budget):
 # Grad und Elementsymbole der Nachbarn als erste Schranke. Verbleibende
 # Kandidaten dynamisch anhand bereits belegter Nachbarn einschränken.
 def weg(w):return w if art==2 else int(w>0)
 def farben(t):
  e,h,r=t
  return [(e[i],h[i] if art else None,tuple(sorted((e[j],weg(w))for j,w in r[i].items())))for i in range(len(e))]
 f,g=farben(a),farben(b)
 if Counter(f)!=Counter(g):return None
 z={};frei=set(range(len(f)))
 listen=[[j for j,y in enumerate(g)if x==y]for x in f]
 def schritt():
  budget[0]-=1
  fordere(budget[0]>=0,'Abgleich zu komplex. Eine eindeutige Atomzuordnung angeben.')
  if not frei:return [z[i]for i in range(len(f))]
  i=min((i for i in range(len(f))if i not in z),key=lambda i:(-sum(j in z for j in a[2][i]),len(listen[i]),i))
  for j in listen[i]:
   if j not in frei or any(weg(a[2][i].get(k,0))!=weg(b[2][j].get(v,0))for k,v in z.items()):continue
   z[i]=j;frei.remove(j)
   r=schritt()
   if r is not None:return r
   frei.add(j);del z[i]
  return None
 return schritt()

def untersuchen(rohdaten,*,cid,formel,sha256,orte,bindungen,zuordnung=None,hoehe=152):
 """zuordnung[i] ist der nullbasierte Index im SDF, einschließlich der dort aufgeführten H."""
 q=pubchem.lesen(rohdaten,cid=cid,formel=formel,sha256=sha256)
 geruest.zeichnen('pruefung','Interner Vergleich der Bindungstopologie.',orte,bindungen,hoehe=hoehe)
 ids=q['schwer'];n=len(ids)
 e=[v[0]for v in orte];f=[q['atome'][i][0]for i in ids]
 fordere(len(e)==n and Counter(e)==Counter(f),'Schweratome und Elemente stimmen nicht überein.')
 g=[{} for _ in ids];h=[{} for _ in ids];wasserstoff=[0]*n
 for i,j,w in bindungen:g[i][j]=g[j][i]=w
 nr={v:i for i,v in enumerate(ids)}
 for i,j,w in q['bindungen']:
  if i in nr and j in nr:
   u,v=nr[i],nr[j];h[u][v]=h[v][u]=w
  else:
   fordere((i in nr)!=(j in nr)and w==1,'Unerwartete H-Bindung.')
   wasserstoff[nr[i]if i in nr else nr[j]]+=1
 for i,t in enumerate(f):
  fordere(sum(h[i].values())+wasserstoff[i]==geruest._valenz[t],'Andere Valenz als im Zeichenmodell.')
 implizit=[geruest._valenz[t]-sum(g[i].values())for i,t in enumerate(e)]
 fordere(sum(implizit)==sum(wasserstoff),'Die Gesamtzahl der Wasserstoffe weicht ab.')
 if zuordnung is None:
  budget=[25000];p=None
  for art in (2,1,0):
   p=_suche((e,implizit,g),(f,wasserstoff,h),art,budget)
   if p is not None:break
  fordere(p is not None,'Die Schweratomgerüste sind verschieden.')
 else:
  fordere(type(zuordnung)==list and len(zuordnung)==n and all(type(i)==int for i in zuordnung) and set(zuordnung)==set(ids),'Jedes Schweratom des SDF genau einmal zuordnen.')
  p=[nr[i]for i in zuordnung]
  fordere(all(e[i]==f[j] and {p[t]for t in g[i]}==set(h[j])for i,j in enumerate(p)),'Die Zuordnung bewahrt das Gerüst nicht.')
 deltaH=[[i,wasserstoff[j],implizit[i]]for i,j in enumerate(p)if wasserstoff[j]!=implizit[i]]
 deltaB=[[i,j,h[p[i]][p[j]],w]for i,j,w in bindungen if h[p[i]][p[j]]!=w]
 return dict(befund='H-Verteilung'if deltaH else 'Bindungsordnung'if deltaB else 'gleich',bildZuSdf=[ids[j]for j in p],wasserstoff=deltaH,bindungen=deltaB,stereoGeprueft=False)

def bestaetigen(*args,**kwargs):
 """Streng. Abweichungen vor einer Übernahme immer fachlich auflösen."""
 r=untersuchen(*args,**kwargs)
 fordere(r['befund']=='gleich','2D und 3D weichen ab. '+r['befund']+' anhand von untersuchen() und Fachquelle klären.')
 return r
