"""Fachliche Eigenschaften einer reduzierten Messspur gegen die autorisierte Originalreihe prüfen.
Keine Downloads, keine Paketausführung. Die Quelle und die Transformation bleiben Entscheidungen der Autoren.
"""
import math,re,hashlib
from pathlib import Path
from bisect import bisect_right
from decimal import Decimal,ROUND_HALF_UP,localcontext
from itertools import groupby

def zahl(x):
 if type(x) not in (int,float,Decimal):raise ValueError('Nur endliche Messzahlen erlaubt')
 try:z=float(x)
 except (OverflowError,TypeError):raise ValueError('Zahl zu groß')
 if not math.isfinite(z):raise ValueError('Keine endliche Zahl')
 return z
def text(s):
 if not isinstance(s,str) or not s.strip():raise ValueError('Angabe fehlt')
 return s.strip()
def dateinachweis(datei,erwartet):
 if not re.fullmatch('[a-f0-9]{64}',text(erwartet)):raise ValueError('SHA-256 muss vollständig vorliegen')
 h=hashlib.sha256()
 with Path(datei).open('rb') as f:
  for block in iter(lambda:f.read(1024*1024),b''):h.update(block)
 if h.hexdigest()!=erwartet:raise ValueError('Die geladene Datei weicht vom dokumentierten Stand ab')
 return erwartet
def zusammen(werte,bei_gleichem_x='abbruch'):
 if bei_gleichem_x not in ('abbruch','letzter','erster','mittel'):raise ValueError('Regel für doppelte Werte unbekannt')
 paar=[]
 for p in werte:
  if not isinstance(p,(list,tuple)) or len(p)!=2:raise ValueError('Geordnete Zahlenpaare nötig')
  x,y=map(zahl,p)
  if paar and x<paar[-1][0]:raise ValueError('Rückläufige Koordinate. Messphasen getrennt prüfen.')
  paar.append((x,y))
 out=[]
 for x,g in groupby(paar,key=lambda p:p[0]):
  y=[p[1] for p in g]
  if len(y)>1 and bei_gleichem_x=='abbruch':raise ValueError('Doppelte Koordinate. Erst fachlich entscheiden.')
  wert=y[-1] if bei_gleichem_x=='letzter' else math.fsum(y)/len(y) if bei_gleichem_x=='mittel' else y[0]
  out.append((x,zahl(wert)))
 if len(out)<2:raise ValueError('Zu wenige verschiedene Koordinaten')
 return out,len(paar)-len(out)
class Spur:
 def __init__(self,werte,bei_gleichem_x='abbruch'):
  self.werte,self.doppelt=zusammen(werte,bei_gleichem_x)
  self.x,self.y=map(list,zip(*self.werte))
  self.regel=bei_gleichem_x
 def wert(self,x):
  x=zahl(x)
  if x<self.x[0] or x>self.x[-1]:raise ValueError('Außerhalb der Messzeit oder des Messwegs')
  i=bisect_right(self.x,x)-1
  if self.x[i]==x:return self.y[i]
  d=zahl(self.x[i+1]-self.x[i])
  return zahl(self.y[i]+(self.y[i+1]-self.y[i])*((x-self.x[i])/d))
 def bereich(self,a,b):
  a,b=zahl(a),zahl(b)
  if not a<b:raise ValueError('Leeres Intervall')
  return [(a,self.wert(a))]+[(x,y) for x,y in self.werte if a<x<b]+[(b,self.wert(b))]
 def flaeche(self,a,b):
  p=self.bereich(a,b)
  return zahl(math.fsum(zahl((x1-x0)*((y0+y1)/2)) for (x0,y0),(x1,y1) in zip(p,p[1:])))
 def sekante(self,a,b):
  a,b=zahl(a),zahl(b)
  if not a<b:raise ValueError('Reihenfolge der Endpunkte')
  return zahl((self.wert(b)-self.wert(a))/zahl(b-a))
 def gipfel(self,a,b):
  p=self.bereich(a,b)
  wert=max(y for x,y in p)
  return wert,[x for x,y in p if y==wert]
 def schwelle(self,a,b,h,richtung,verfahren='ersteProbe'):
  p=self.bereich(a,b);h=zahl(h)
  if richtung not in ('auf','ab') or verfahren not in ('ersteProbe','linear'):raise ValueError('Schwellenregel unbekannt')
  if verfahren=='ersteProbe' and (p[0][0] not in self.x or p[-1][0] not in self.x):raise ValueError('Zeitfenster an tatsächlichen Messpunkten enden lassen')
  trifft=(lambda y:y<=h) if richtung=='ab' else (lambda y:y>=h)
  if trifft(p[0][1]):raise ValueError('Bereits am Anfang erreicht')
  for (x0,y0),(x1,y1) in zip(p,p[1:]):
   if trifft(y1):
    return x1 if verfahren=='ersteProbe' else zahl(x0+(h-y0)/zahl(y1-y0)*zahl(x1-x0))
  raise ValueError('Schwelle nicht erreicht')
def rund(wert,schritt):
 wert,schritt=zahl(wert),zahl(schritt)
 if schritt<=0:raise ValueError('Schritt muss positiv sein')
 with localcontext() as c:
  c.prec=48
  z=Decimal(str(wert))/Decimal(str(schritt))
  if abs(z)>2**52:raise ValueError('Auflösung nicht sicher darstellbar')
  return zahl(z.to_integral_value(rounding=ROUND_HALF_UP)*Decimal(str(schritt)))
def vergleich(name,einheit,roh,modell,schritt,grenze):
 a,b,k,g=map(zahl,[roh,modell,schritt,grenze])
 if g<0:raise ValueError('Fehlerschranke kleiner null')
 x,y=rund(a,k),rund(b,k)
 if x!=y:raise ValueError('Die Darstellung verändert die erwartete Antwort bei '+text(name))
 if abs(a-b)>g:raise ValueError('Abweichung zu groß bei '+text(name))
 return dict(name=text(name),einheit=text(einheit),original=a,darstellung=b,differenz=abs(a-b),grenze=g,raster=k,gerundet=x)
def protokoll(original,abgeleitet,quelle,lizenz,bearbeitung,einheiten,werte):
 if not isinstance(einheiten,(tuple,list)) or len(einheiten)!=2:raise ValueError('Beide Achseneinheiten angeben')
 if not isinstance(werte,list) or not werte:raise ValueError('Keine Messgegenprobe')
 aus=[]
 for t in werte:
  if not isinstance(t,dict) or not {'name','einheit','original','darstellung','raster','grenze'}<=t.keys():raise ValueError('Unvollständige Prüfung')
  neu=vergleich(*(t[k] for k in ('name','einheit','original','darstellung','raster','grenze')))
  if neu!=t or any(p['name']==neu['name'] for p in aus):raise ValueError('Abweichender oder doppelter Nachweis')
  aus.append(neu)
 return dict(roh=dateinachweis(*original),modell=dateinachweis(*abgeleitet),quelle=text(quelle),lizenz=text(lizenz),bearbeitung=text(bearbeitung),einheiten=[text(k) for k in einheiten],proben=aus)
