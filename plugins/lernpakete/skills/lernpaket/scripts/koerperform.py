"""Formtreue starrer Gruppen in 3D und Lage der Kontaktstellen prüfen. Nur numerische Daten, kein Fremdcode."""
import math
try:
 import numpy as np
except ImportError as e:raise SystemExit('Für die 3D-Gegenprobe NumPy im Prüfprojekt bereitstellen.') from e

def _daten(x,dim):
 # Die Anwendung übergibt eine Liste von Punkten oder ein numerisches Array in physischen Einheiten.
 v=np.asarray(x)
 if v.ndim!=dim or v.shape[-1]!=3 or v.dtype.kind not in 'iuf':raise ValueError('Kartesische 3D-Koordinaten als Zahlen liefern.')
 w=v.astype(float)
 if not np.isfinite(w).all():raise ValueError('Keine fehlenden oder unendlichen Werte erlaubt.')
 return w

def _grenze(t):
 if isinstance(t,bool) or not isinstance(t,(float,int)) or not math.isfinite(t) or t<=0:
  raise ValueError('Eine positive, endliche Toleranz in der Einheit der Modellpunkte angeben.')
 return t

def starr(vorher,nachher,toleranz):
 """Prüft die Erhaltung der Form für alle korrespondierenden Eckpunkte, ohne Spiegelung.
 Die Referenz muss einen räumlichen Körper beschreiben. Flache Dreiecke belegen keine Händigkeit.
 """
 tol=_grenze(toleranz)
 a=_daten(vorher,2);b=_daten(nachher,2)
 if a.shape!=b.shape or a.shape[0]<4:raise ValueError('Jeweils mindestens vier Punkte in identischer Reihenfolge erforderlich.')
 ca=a.mean(axis=0);cb=b.mean(axis=0)
 x=a-ca;y=b-cb
 if not np.isfinite(x).all() or not np.isfinite(y).all():raise ValueError('Koordinatenbereich zu groß.')
 for werte in (x,y):
  sig=np.linalg.svd(werte,compute_uv=False)
  if sig[-1]<=max(tol*math.sqrt(len(x)),sig[0]*1.e-11):raise ValueError('Tiefe im Vergleich zur Toleranz nicht zuverlässig messbar.')
 # Orientierte orthogonale Prokrustes-Anpassung für Zeilenvektoren.
 u,s,vt=np.linalg.svd(x.T@y)
 if np.linalg.det(u@vt)<0:raise ValueError('Spiegelung oder falsche Zuordnung der Punkte.')
 r=u@vt
 if not np.allclose(r.T@r,np.eye(3),atol=1.e-10,rtol=0) or not math.isclose(np.linalg.det(r),1,abs_tol=1.e-10):
  raise ValueError('Ungültige Drehung.')
 diff=np.linalg.norm(x@r-y,axis=1)
 index=int(diff.argmax())
 if not np.isfinite(diff).all() or diff[index]>tol:
  raise ValueError(f'Punkt {index} weicht um {diff[index]:.7g} ab. Grenze {tol:.7g}.')
 return dict(punkte=len(a),maximum=float(diff[index]),rms=float(np.linalg.norm(diff)/math.sqrt(len(a))),
  drehung=r.tolist(),versatz=(cb-ca@r).tolist())

def folge(modell,punkt):
 """Transformiert einen bekannten Gelenk- oder Griffpunkt mit der gemessenen Bewegung einer starren Gruppe."""
 p=_daten(punkt,1);r=_daten(modell['drehung'],2);t=_daten(modell['versatz'],1)
 if r.shape!=(3,3) or not np.allclose(r.T@r,np.eye(3),atol=1.e-9,rtol=0) or not math.isclose(np.linalg.det(r),1,abs_tol=1.e-9):raise ValueError('Keine Starrkörperbewegung.')
 return (p@r+t).tolist()

def abstand(a,b,toleranz):
 """Paarweiser Abstand etwa für zwei getrennt bewegte Gelenkhälften oder einen vorgegebenen Berührpunkt."""
 t=_grenze(toleranz)
 d=float(np.linalg.norm(_daten(a,1)-_daten(b,1)))
 if not math.isfinite(d) or d>t:raise ValueError(f'Kontakt verfehlt. Abstand {d:.7g}, Grenze {t:.7g}.')
 return d

def begrenzung(punkte,untere,obere,spiel=0.0):
 """Prüft die absolute Lage im ursprünglichen Koordinatensystem vor Reduktion und gemeinsamer Zentrierung."""
 v=_daten(punkte,2)
 if not len(v):raise ValueError('Keine Punkte im Modellteil.')
 g=_daten([untere,obere],2)
 if g.shape!=(2,3) or np.any(g[0]>=g[1]):raise ValueError('Je Achse zwei geordnete Grenzen angeben.')
 if type(spiel) not in (int,float) or not math.isfinite(spiel) or spiel<0:raise ValueError('Nichtnegative Toleranz erforderlich.')
 zuweit=(v<g[0]-spiel)|(v>g[1]+spiel)
 if np.any(zuweit):
  j,i=np.argwhere(zuweit)[0]
  raise ValueError(f'Punkt {j} auf Achse {"xyz"[i]} außerhalb des vorgesehenen Bereichs. Quelle, Körperseite und Einheit prüfen.')
 return dict(punkte=len(v),minimum=v.min(0).tolist(),maximum=v.max(0).tolist())
