"""Lineare Achsen einer Messaufnahme an mindestens drei abgelesenen Teilstrichen prüfen.
Festgehaltene Pixelkoordinaten, kein Zugriff auf externe Dateien, keine Ausführung von Modellcode.
"""
from fractions import Fraction
from hashlib import sha256
import re
def achse(datei,bildhash,pixelzahl,striche,*,toleranz=1):
 """Paare (Pixel, Messwert) vom kleinen zum großen Pixel. Referenzdatei als unveränderte Bytes.
 Erster und letzter Strich legen die Skala fest. Unabhängige Zwischenmarken prüfen sie.
 """
 def erwarte(b,m):
  if not b:raise ValueError(m)
 def zahl(x):
  erwarte(type(x) in (str,int,float)and re.fullmatch(r'[-+]?[0-9]{1,14}(?:[.][0-9]{1,10})?',str(x)),'Zahl oder Dezimaltext ohne Einheit erwartet.')
  return Fraction(str(x))
 erwarte(type(datei)is bytes and 0<len(datei)<=30*1024*1024 and sha256(datei).hexdigest()==bildhash,'Bilddatei oder Prüfsumme falsch.')
 erwarte(type(pixelzahl)is int and 3<=pixelzahl<=100000,'Ungültige Bildausdehnung.')
 erwarte(type(striche)in(list,tuple) and 3<=len(striche)<=1024,'Mindestens drei Referenzen nötig.')
 t=zahl(toleranz);erwarte(0<=t<=3,'Zu große oder negative Ablesetoleranz.')
 def px(x):
  p=zahl(x);erwarte(0<=p<=pixelzahl-1,'Außerhalb des Bilds.')
  return p
 paare=[]
 for u in striche:
  erwarte(type(u) in (tuple,list) and len(u)==2,'Jeweils Pixel und Messwert angeben.')
  paare.append((px(u[0]),zahl(u[1])))
 x0,y0=paare[0];x1,y1=paare[-1]
 erwarte(x1>x0 and y0!=y1,'Achse ohne Ausdehnung.')
 faktor=(y1-y0)/(x1-x0)
 def wert(x):return y0+(x-x0)*faktor
 for (x,y),(a,b)in zip(paare,paare[1:]):
  erwarte(a-x>2*t and (b-y)*faktor>0,'Reihenfolge, Monotonie oder Teilstrichabstand ungeeignet.')
 fehler=max(abs((wert(x)-y)/faktor)for x,y in paare)
 erwarte(fehler<=t,'Zwischenmarken widersprechen einer linearen Skala.')
 def messung(ort,raster,soll,*,start=None,ortfehler=0):
  """Nur eindeutige gerundete Werte, bei Intervallen mit zwei unabhängigen Ableseunsicherheiten."""
  p=px(ort);u=px(start)if start is not None else None
  delta=zahl(raster);ziel=zahl(soll);e=zahl(ortfehler)
  erwarte(x0<=p<=x1 and (u is None or x0<=u<=x1),'Außerhalb des kalibrierten Bereichs.')
  erwarte(delta>0 and ziel%delta==0 and e>=0,'Ungültiges Raster oder Messziel.')
  roh=wert(p) if u is None else (p-u)*faktor
  fehlergrenze=abs(faktor)*(e+t)*(1 if u is None else 2)
  erwarte(abs(roh-ziel)+fehlergrenze<delta/2,'Markierung ergibt keinen eindeutigen Sollwert. Raster oder Aufgabe ändern.')
  return dict(roh=float(roh),ziel=float(ziel),schritt=float(delta),groessterFehlerInPixeln=float(fehler),
   pixelzahl=pixelzahl,kalibrierung=[[float(x),float(y)]for x,y in paare],messpunkt=float(p),start=None if u is None else float(u),
   achsentoleranz=float(t),punkttoleranz=float(e),unsicherheit=float(fehlergrenze),bildhash=bildhash)
 return messung
