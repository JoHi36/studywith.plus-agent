"""Begrenzte, transparente Skelettformeln aus einem begrenzten, ebenen Bindungsgraphen."""
import base64,math,re
from html import escape
from collections import deque
from itertools import combinations
from messband import fordere,wort

_valenz={'C':4,'O':2,'N':3,'F':1,'Cl':1,'Br':1,'I':1,'S':2,'P':5}
_ton={'C':('ink','#fafafa'),'O':('protein-b','#ff7a75'),'N':('water','#9fd8ff'),'S':('protein-c','#ffc233'),'P':('protein-d','#7fd8cc'),'Cl':('protein','#1fb5a6'),'Br':('protein-e','#c9a27e')}
def farbe(e):
 k,v=_ton.get(e,_ton['C'])
 return 'var(--ds-figure-'+k+', '+v+')'
def _pfad(adj,i,j):
 q=deque([[i]]);besucht={i}
 while q:
  a=q.popleft()
  for k in sorted(adj[a[-1]]):
   if len(a)==1 and k==j:continue
   if k==j:return a+[k]
   if k not in besucht:besucht.add(k);q.append(a+[k])
 return []
def _abstand(p,a,b):
 x,y=a;u,v=b[0]-x,b[1]-y
 t=max(0,min(1,((p[0]-x)*u+(p[1]-y)*v)/(u*u+v*v)))
 return math.hypot(p[0]-x-t*u,p[1]-y-t*v)
def _seite(a,b,p):return (b[0]-a[0])*(p[1]-a[1])-(b[1]-a[1])*(p[0]-a[0])
def _format(v):return str(round(v,2))
def zeichnen(kennung,alt,orte,bindungen,*,hoehe=152,ladungen=None,oxo=None):
 """Liste [Element, x, y] in ebenen Koordinaten, y nach oben. Bindungen [i, j, Ordnung] ab null."""
 fordere(type(kennung)==str and re.fullmatch('[a-z][a-z0-9-]{1,61}',kennung),'Kurze Bildkennung verwenden.')
 wort(alt,320)
 fordere(type(hoehe)==int and 108<=hoehe<=266,'Höhe 108 bis 266.')
 fordere(type(orte)==list and 2<=len(orte)<=32,'Zwei bis 32 Schweratome.')
 n=len(orte)
 fordere(type(bindungen)==list and n-1<=len(bindungen)<=min(40,n+7),'Anzahl der Bindungen prüfen.')
 val=[0]*n;adj=[set()for _ in orte];e=[];pos=[]
 for a in orte:
  fordere(type(a)==list and len(a)==3 and type(a[0])==str and a[0]in _valenz,'Unbekanntes Element oder falsche Punktdaten.')
  fordere(all(type(z)in (float,int)and -100<=z<=100 for z in a[1:]),'Begrenzte Koordinaten erwartet.')
  e.append(a[0]);pos.append((float(a[1]),-float(a[2])))
 fordere('C'in e,'Kohlenstoffgerüst erwartet.')
 soll=[_valenz[t]for t in e];q=[0]*n
 if ladungen is not None:
  fordere(type(ladungen)==list and 1<=len(ladungen)<=min(8,n),'Ein bis acht gezielte Formalladungen.')
  for paar in ladungen:
   fordere(type(paar)==list and len(paar)==2 and all(type(u)==int for u in paar),'Zwei Ganzzahlen für Position und Ladung.')
   i,z=paar
   fordere(0<=i<n and q[i]==0 and (e[i],z)in {('N',1),('O',-1),('S',1),('S',-1)},'Nur N⁺, O⁻, S⁺ und S⁻ einmal je Stelle.')
   q[i]=z;soll[i]+=z
 if oxo is not None:
  fordere(type(oxo)==list and 1<=len(oxo)<=4 and all(type(i)==int and 0<=i<n and e[i]=='S'and q[i]==0 for i in oxo)and len(set(oxo))==len(oxo),'Ein bis vier verschiedene neutrale Oxoschwefelzentren.')
  for i in oxo:soll[i]=6
 for b in bindungen:
  fordere(type(b)==list and len(b)==3 and all(type(z)==int for z in b),'Ganzzahlige Bindungsdaten verwenden.')
  i,j,g=b
  fordere(0<=i<n and 0<=j<n and i!=j and j not in adj[i]and 1<=g<=3,'Doppelte, ungültige oder unbekannte Bindung.')
  for u,v in [(i,j),(j,i)]:
   adj[u].add(v);val[u]+=g
   fordere(val[u]<=soll[u],'Unzulässige Bindungssumme.')
 if 'P' in e:
  fordere(e.count('P')<=3,'Höchstens drei Phosphate.')
  for i,t in enumerate(e):
   if t!='P':continue
   nach=[(a+b-i,w)for a,b,w in bindungen if i in (a,b)]
   fordere(len(nach)==4 and sorted(w for j,w in nach)==[1,1,1,2] and all(e[j]=='O' for j,w in nach),'Nur Phosphat mit vier O und einem formalen P=O.')
   for j,w in nach:
    if w==2:fordere(len(adj[j])==1 and not q[j],'Das formal doppelt gebundene O muss terminal und neutral sein.')
    if w==1:
     rest=adj[j]-{i}
     fordere(not rest or len(rest)==1 and e[next(iter(rest))]in('P','C') and not q[j],'Nur O zu C, O zu P oder terminales OH beziehungsweise O⁻.')
 for i in oxo or []:
  nach=[(a+b-i,w)for a,b,w in bindungen if i in (a,b)]
  doppelt=[j for j,w in nach if w==2]
  fordere(len(doppelt)in (1,2)and len(nach)==2+len(doppelt)and sum(w==1 for j,w in nach)==2 and all(e[j]=='O'and len(adj[j])==1 and not q[j]for j in doppelt),'Ein oder zwei terminale S=O und zwei Einfachbindungen erforderlich.')
  soll[i]=val[i]
 for i in range(n):
  if q[i]and e[i]=='S':fordere(val[i]==soll[i]and len(adj[i])==val[i],'Nur S⁻ mit einer und S⁺ mit drei Einfachbindungen.')
 offen=[0];gesehen=set()
 while offen:
  i=offen.pop()
  if i not in gesehen:gesehen.add(i);offen.extend(adj[i]-gesehen)
 fordere(len(gesehen)==n,'Getrennte Moleküle einzeln darstellen.')
 X,Y=zip(*pos);mx=(min(X)+max(X))/2;my=(min(Y)+max(Y))/2
 ab=max(X)-min(X);cd=max(Y)-min(Y)
 fordere(max(ab,cd)>.001,'Koordinaten zusammengefallen.')
 scale=min(82,274/max(.001,ab),(hoehe-42)/max(.001,cd))
 p=[(170+(a-mx)*scale,hoehe/2+(b-my)*scale)for a,b in pos]
 nam=[]
 for i,s in enumerate(e):
  h=soll[i]-val[i];rechts=sum(p[j][0]-p[i][0]for j in adj[i])>1
  zus=['','H','H₂','H₃'][h]if s!='C'else ''
  nam.append(''if s=='C'else (zus+s if rechts else s+zus)+('⁺'if q[i]>0 else'⁻'if q[i]<0 else''))
 def rand(i):return 0 if not nam[i]else 6.4*len(nam[i])+5.7
 for i,j in combinations(range(n),2):
  fordere(math.dist(p[i],p[j])>=max(18,rand(i)+rand(j)+10),'Zu enge Beschriftung oder übereinanderliegende Atome.')
 for i,j,g in bindungen:
  a,b=p[i],p[j];d=math.dist(a,b)
  if q[i]or q[j]or oxo or 'P' in (e[i],e[j]):fordere(d>=rand(i)+rand(j)+13,'Zu wenig Platz für den Bindungsstrich.')
  fordere(19<=d<=152,'Unleserliche Bindungslänge.')
  for k,c in enumerate(p):
   if k not in(i,j):fordere(_abstand(c,a,b)>=max(11,rand(k)+3),'Eine Bindung verdeckt ein weiteres Atom.')
 for (i,j,g),(u,v,t)in combinations(bindungen,2):
  if len({i,j,u,v})<4:continue
  a,b,c,d=p[i],p[j],p[u],p[v]
  fordere(not(_seite(a,b,c)*_seite(a,b,d)<0 and _seite(c,d,a)*_seite(c,d,b)<0),'Bindungen kreuzen sich.')
 for i,z in enumerate(adj):
  for j,k in combinations(z,2):
   a,b,c=math.dist(p[i],p[j]),math.dist(p[i],p[k]),math.dist(p[j],p[k])
   if not nam[i] and len(z)==2:
    fordere(sum(g==2 and i in(u,v)for u,v,g in bindungen)<2,'Kumulierte Doppelbindungen mit eigenem Modell darstellen.')
    gestreckt=(a*a+b*b-c*c)/(2*a*b)<=-.997
    dreifach=any(g==3 and i in(u,v)for u,v,g in bindungen)
    fordere(gestreckt==dreifach,'Lineare Dreifachbindung oder verdecktes C-Atom prüfen.')
 # Bei einer linearen Dreifachbindung bleiben die Endpunkte der kurzen Außenstriche sichtbar.
 tinte=farbe('C');teile=[]
 def linie(x,y,u,v,d):
  a,b,c,f,g=map(_format,[x,y,u,v,d])
  teile.append(f'<line x1="{a}" y1="{b}" x2="{c}" y2="{f}" stroke="{tinte}" stroke-width="{g}"/>')
 for i,j,g in bindungen:
  (x,y),(u,v)=p[i],p[j];d=math.hypot(u-x,v-y);dx,dy=(u-x)/d,(v-y)/d
  ring=_pfad(adj,i,j)if g==2 else []
  offset=min(6.6,max(3.9,.105*d));stift=min(3.1,max(1.95,d*.049))
  if ring:
   innen=sum(_seite(p[i],p[j],p[k])for k in ring)
   fordere(abs(innen)>2,'Ringfläche zu klein.')
   striche=[(0,0),(math.copysign(offset,innen),min(d*.164,offset))]
  elif g==2:striche=[(-offset/2,0),(offset/2,0)]
  elif g==3:striche=[(-offset,2.4),(0,0),(offset,2.4)]
  else:striche=[(0,0)]
  for o,s in striche:
   l,r=max(s,rand(i)),max(s,rand(j))
   linie(x+dx*l-dy*o,y+dy*l+dx*o,u-dx*r-dy*o,v-dy*r+dx*o,stift)
 for i,t in enumerate(nam):
  if not t:continue
  x,y=p[i]
  teile.append(f'<text x="{_format(x)}" y="{_format(y+6.6)}" font-size="19" font-weight="650" fill="{farbe(e[i])}" text-anchor="middle">{t}</text>')
 s=f'<svg xmlns="http://www.w3.org/2000/svg" width="1020" height="{hoehe*3}" viewBox="0 0 340 {hoehe}" role="img" font-family="Outfit, sans-serif" stroke-linecap="round" stroke-linejoin="round"><title>{escape(alt)}</title>'+''.join(teile)+'</svg>'
 return dict(id=kennung,alt=alt,type='image/svg+xml',data=base64.b64encode(s.encode()).decode('ascii'),credit='Studywith.plus · Eigene Skelettformel, schematisch.')
