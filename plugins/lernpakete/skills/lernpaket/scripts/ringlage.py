"""Räumliche und projizierte Winkel eines sechsatomigen Sessels. Nutzt ausschließlich den strukturierten Molekülvertrag."""
from math import hypot,fsum,cos,sin,acos,degrees
from molekuel import struktur,reihe
from messband import ganz,fordere

def _diff(a,b):return tuple(x-y for x,y in zip(a,b))
def _skalar(a,b):return fsum(u*v for u,v in zip(a,b))
def _kreuz(a,b):return tuple(a[i-2]*b[i-1]-a[i-1]*b[i-2]for i in range(3))
def _norm(a):
 d=hypot(*a);fordere(d>1e-6,'Unbestimmte Raumrichtung.')
 return tuple(x/d for x in a)
def _projektion(v,a,b):
 x,y,z=v
 return (cos(b)*x+sin(b)*(sin(a)*y+cos(a)*z),cos(a)*y-sin(a)*z)
def _winkel(a,b):
 if min(hypot(*a),hypot(*b))<1e-7:return None
 return round(degrees(acos(min(1.,abs(_skalar(_norm(a),_norm(b)))))),4)
def sessel(stoff,ring,aeste):
 """Ring in Umlaufrichtung, Äste als Paare aus Ringindex und direkt gebundenem Außenatom. Nullbasiert."""
 s=struktur(stoff);a=s['atome'];b=s['bindungen']
 fordere(s['blick'] is not None,'Startansicht festlegen.')
 r=list(map(ganz,reihe(ring,6)))
 fordere(len(set(r))==6 and all(0<=i<len(a)for i in r),'Sechs verschiedene Ringatome angeben.')
 fordere(type(aeste)==list and 1<=len(aeste)<=6,'Ein bis sechs zu vergleichende Bindungen wählen.')
 k={tuple(sorted((i,j))):w for i,j,w in b}
 u={tuple(sorted((i,j)))for i,j in zip(r,r[1:]+r[:1])}
 fordere({(i,j)for i,j in k if i in r and j in r}==u and all(k[p]==1 for p in u),'Genau sechs aufeinanderfolgende Einfachbindungen im Ring erwartet.')
 p=[q[1:]for q in a];m=[fsum(p[i][j]for i in r)/6 for j in range(3)]
 v=[_diff(p[i],m) for i in r]
 kreuze=[_kreuz(x,y)for x,y in zip(v,v[1:]+v[:1])]
 n=_norm(tuple(map(fsum,zip(*kreuze))))
 fordere(all(_skalar(kr,n)>.08 for kr in kreuze),'Ring ist in der Projektion auf die Mittelebene nicht konvex.')
 h=[_skalar(t,n)for t in v]
 fordere(all(.08<=abs(x)<=.52 and x*y<0 for x,y in zip(h,h[1:]+h[:1])),'Keine eindeutige Sesselgestalt in Ångström.')
 axis=_projektion(n,*s['blick'])
 frei=set();werte=[]
 for paar in aeste:
  i,j=map(ganz,reihe(paar,2))
  fordere(i in r and 0<=j<len(a) and j not in r and j not in frei and k.get(tuple(sorted((i,j))))==1,'Nur verschiedene unmittelbar am Ring gebundene Außenatome angeben.')
  fordere(sum(tuple(sorted((t,j)))in k for t in r)==1,'Das Außenatom darf keine Ringbrücke sein.')
  frei.add(j);v=_diff(p[j],p[i]);w=_winkel(n,v)
  bild=_winkel(axis,_projektion(v,*s['blick']))if hypot(*axis)>.15 else None
  werte.append(dict(ringatom=i,ast=j,raum=w,ansicht=bild,bereich='axial' if w<=24 else 'seitlich' if w>=44 else 'Grenzfall'))
 return dict(hoehen=[round(z,4)for z in h],werte=werte)
def trennbar(bericht):
 """Für Aufgaben, die genau eine axiale Bindung und mehrere laterale Alternativen zeigen."""
 f=bericht['werte'];w=[e for e in f if e['bereich']=='axial'];q=[e for e in f if e['bereich']=='seitlich']
 return len(w)==1 and bool(q) and len(f)==len(q)+1 and all(e['ansicht']is not None for e in f) and min(e['ansicht'] for e in q)-w[0]['ansicht']>=16
