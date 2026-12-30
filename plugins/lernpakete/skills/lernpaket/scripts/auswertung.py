"""Prüft vor dem Zeichnen die ablesbaren Differenzen, getrennte Eingaben und Nenner in Mengenaufgaben. Ohne externe Bibliotheken."""
from fractions import Fraction
from decimal import Decimal
import re

def fordere(ok,text):
 if not ok:raise ValueError(text)

def zahl(x):
 if type(x)==int:
  fordere(abs(x)<=10**12,'Betrag zu groß.')
  return Fraction(x)
 fordere(type(x)==str and 1<=len(x)<=28 and re.fullmatch(r'-?(0|[1-9][0-9]{0,11})(\.[0-9]{1,14})?',x),'Ganze Zahl oder begrenzte Dezimalzeichenfolge erwartet.')
 return Fraction(Decimal(x))

def ziffern(x,n):
 # Dezimal gerundet, bei exakter Hälfte vom Nullpunkt weg.
 q,r=divmod(abs(x.numerator)*10**n,x.denominator)
 return (-1 if x<0 else 1)*(q+int(2*r>=x.denominator))

def druck(x,n):
 z=ziffern(x,n);s=str(abs(z)).zfill(n+1)
 return ('-' if z<0 else '')+(s[:-n]+'.'+s[-n:] if n else s)

def abstaende(messwerte,nachkomma,maximal=6):
 """Kleinste Dezimalstellenzahl für eine streng wachsende Reihe. Alle Differenzen müssen sich aus der Anzeige korrekt berechnen lassen."""
 fordere(type(messwerte)==list and 2<=len(messwerte)<=2048,'Zwei bis 2048 Messwerte erforderlich.')
 fordere(type(nachkomma)==type(maximal)==int and 0<=nachkomma<=maximal<=9,'Anzeigegenauigkeit prüfen.')
 xs=[zahl(q) for q in messwerte]
 ds=[b-a for a,b in zip(xs,xs[1:])]
 fordere(all(d>0 and ziffern(d,nachkomma)>0 for d in ds),'Abstände müssen bei der geforderten Genauigkeit unterscheidbar und positiv sein.')
 ziele=[druck(d,nachkomma)for d in ds]
 for n in range(nachkomma,maximal+1):
  sichtbar=[druck(v,n)for v in xs]
  x=[Fraction(t)for t in sichtbar]
  if all(druck(b-a,nachkomma)==t for a,b,t in zip(x,x[1:],ziele)):
   return dict(stellen=n,anzeige=sichtbar,differenzen=ziele)
 raise ValueError('Die sichtbaren Differenzen widersprechen der Auswertung. Mehr Stellen oder andere Skala wählen.')

def getrennt(eingaben,masse):
 """Zielwerte unabhängig eingebbar, Anfangswerte verschieden und beide Ziele im Raster."""
 fordere(type(eingaben)==list and len(eingaben)==len(masse),'Messfeld und gesuchte Ausgangsgröße brauchen eigene Eingaben.')
 ids=[];zustaende=1
 for a,ziel in zip(eingaben,masse):
  fordere(type(a)==dict and a.get('kind')=='number' and type(a.get('id'))==str and re.fullmatch('[a-zA-Z][a-zA-Z0-9_-]{0,47}',a['id']),'Eindeutige numerische Eingabe erwartet.')
  fordere(a['id'] not in ids,'Die Eingaben haben dieselbe Kennung.')
  ids.append(a['id'])
  lo,hi,schritt,start,erwartet=[zahl(a.get(f)) for f in ('min','max','step','start','expected')]
  fordere(lo<hi and schritt>0 and (hi-lo)%schritt==0 and 1<=(hi-lo)/schritt<=512,'Ungültiges Eingaberaster.')
  fordere(all(lo<=q<=hi and (q-lo)%schritt==0 for q in (start,erwartet)),'Wert außerhalb des Eingaberasters.')
  fordere(start!=erwartet and erwartet==ziel and zahl(a.get('tolerance',0))==0,'Ziel, Start und Genauigkeit der Auswertung prüfen.')
  zustaende*=1+int((hi-lo)/schritt)
 fordere(zustaende<=65536,'Zu viele Kombinationen für eine vollständige Prüfung.')
 return zustaende

def kalibrierung(standards,signal,faktor,eingaben):
 """Lineare Interpolation zwischen benachbarten Standards. Dies ist keine Kurvenanpassung."""
 fordere(type(standards)==list and 2<=len(standards)<=128 and all(type(p)==list and len(p)==2 for p in standards),'Paare aus Konzentration und Signal erwartet.')
 pts=[(zahl(a),zahl(b))for a,b in standards]
 fordere(pts[0][0]>=0 and all(x[0]<y[0]for x,y in zip(pts,pts[1:])),'Konzentration muss steigen.')
 vorzeichen=1 if pts[0][1]<pts[-1][1] else -1
 fordere(all(vorzeichen*(x[1]-y[1])<0 for x,y in zip(pts,pts[1:])),'Kalibrierkurve ist nicht eindeutig.')
 s=zahl(signal);f=zahl(faktor)
 fordere(1<=f<=10000,'Verdünnungsfaktor unzulässig.')
 passend={x+(u-x)*(s-y)/(v-y)for (x,y),(u,v)in zip(pts,pts[1:]) if min(y,v)<=s<=max(y,v)}
 fordere(len(passend)==1,'Messwert außerhalb des Kalibrierbereichs.')
 c=passend.pop();original=c*f
 fordere(f==1 or c>0,'Am Nullpunkt ist die Verdünnung keine eigene Rechenaufgabe.')
 anzahl=getrennt(eingaben,[c] if f==1 else [c,original])
 return dict(feld=str(c),original=str(original),steigend=vorzeichen==1,stellungen=anzahl)

def fraktionen(gesamt,ziel,einsatz,erste,breiten,mindestanteil,stellen=1):
 """Prüft jede zugelassene zusammenhängende Auswahl gegen eine Reinheitsgrenze in Prozent."""
 fordere(type(gesamt)==type(ziel)==list and 2<=len(gesamt)==len(ziel)<=128,'Gleich lange Reihen erforderlich.')
 g=[zahl(v)for v in gesamt];z=[zahl(v)for v in ziel];e=zahl(einsatz);grenze=zahl(mindestanteil)
 fordere(all(0<=a<=b and b>0 for a,b in zip(z,g))and 0<sum(z)<=e,'Widersprüchliche Materialbilanz.')
 fordere(0<=grenze<=100 and type(stellen)==int and 0<=stellen<=4,'Grenze in Prozent und Nachkommastellen prüfen.')
 fordere(type(erste)==type(breiten)==list and 1<=len(erste)<=128 and 1<=len(breiten)<=128,'Startorte und Breiten angeben.')
 for t in (erste,breiten):
  fordere(all(type(k)==int and 1<=k<=len(g)for k in t) and len(set(t))==len(t),'Gültige, eindeutige Startorte und Breiten erwartet.')
 fordere(max(erste)+max(breiten)-1<=len(g) and 2<=len(erste)*len(breiten)<=4096,'Auswahl verlässt die Reihe oder Anzahl der Fenster unzulässig.')
 werte=[]
 for pos in erste:
  for n in breiten:
   sl=slice(pos-1,pos+n-1);gesamtmenge=sum(g[sl]);menge=sum(z[sl]);rein=100*menge/gesamtmenge;aus=100*menge/e
   fordere((rein>=grenze)==(Fraction(druck(rein,stellen))>=grenze),'Gerundete Reinheit täuscht über das Bestehen der Grenze.')
   werte.append((pos,n,menge,gesamtmenge,rein,aus))
 erlaubt=[w for w in werte if w[4]>=grenze]
 fordere(erlaubt,'Mindestanteil unerreichbar.')
 sieg=max(erlaubt,key=lambda w:w[2])
 fordere(sum(ziffern(w[5],stellen)==ziffern(sieg[5],stellen)for w in erlaubt)==1,'Maximum ist mehrdeutig oder für Lernende nicht unterscheidbar.')
 pos,n,m,ganz,rein,aus=sieg
 return dict(erste=pos,anzahl=n,menge=str(m),einsatz=str(e),gemisch=str(ganz),ausbeute=druck(aus,stellen),reinheit=druck(rein,stellen),gleicheBezugsmenge=e==ganz,stellungen=len(werte))
