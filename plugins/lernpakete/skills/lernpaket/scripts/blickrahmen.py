"""Freien Rand einer 3D-Ansicht aus dem unveränderten Dreiecksnetz berechnen."""
import math
from objektblick import pruefen

def einpassen(m,netz,*,rand=4,rundum=False):
 """Liefert eine neue Kamera für die ganze Darstellung. rand gilt je Seite in Prozent."""
 if type(rand)!=int or not 1<=rand<=14 or type(rundum)!=bool:
  raise ValueError('1 bis 14 Prozent Abstand und eine boolesche Rundumwahl angeben.')
 teile,_=pruefen(m,netz)
 if m['ausschnitt']:raise ValueError('Für absichtliche Ausschnitte die Bildmitte selbst setzen.')
 punkte=[tuple(w/30 for w in xyz[j:j+3])for xyz,_,_ in teile for j in range(0,len(xyz),3)]
 a,b=map(math.radians,(m['winkel'],m['neigung']))
 c,s,d,t=math.cos(a),math.sin(a),math.cos(b),math.sin(b)
 def drehen(x,y,z):
  v=c*z-s*x
  return c*x+s*z,d*y-t*v,t*y+d*v
 def zurueck(x,y,z):
  v=d*z-t*y
  return c*x-s*v,d*y+t*z,c*v+s*x
 def zentrum(liste):
  return [(min(a)+max(a))/2 for a in zip(*liste)]
 if rundum:q=zentrum(punkte)
 else:q=zurueck(*zentrum([drehen(*p) for p in punkte]))
 mitte=[max(-500,min(500,round(v))) for v in q]
 def abstand(p):
  delta=tuple(w-v for w,v in zip(p,mitte))
  if rundum:return math.hypot(*delta)
  x,y,_=drehen(*delta)
  return max(abs(x),abs(y))
 weit=max(abstand(p)for p in punkte)
 if weit<1:raise ValueError('Keine hinreichende Ausdehnung in dieser Blickrichtung.')
 zoom=min(360,math.floor((50-rand)*1000/weit))
 if zoom<60:raise ValueError('Die ganze Szene passt bei diesem Rand nicht in die Ansicht.')
 kamera={**m,'mitte':mitte,'zoom':zoom}
 pruefen(kamera,netz)
 return kamera
