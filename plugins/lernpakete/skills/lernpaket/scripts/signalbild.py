"""Optionale Farbhilfe für präzise markierte RGB-Kanäle. Nur Bildlektüre, keine Färbung oder Diagnose."""
import hashlib,io,math
from messband import fordere,felder
from bildmass import mass
import lupe

def protokoll(m,quelle,daten):
 from PIL import Image
 lupe.pruefen(m)
 felder(quelle,'asset sha256 kanaele radius')
 fordere(not m.get('deckend') and m['helligkeit']==100,'Farbspur nur am unveränderten RGB-Bild.')
 fordere(quelle['asset']==m['asset'] and type(daten)==bytes and 24<=len(daten)<=400000 and hashlib.sha256(daten).hexdigest()==quelle['sha256'],'Falsche Bildquelle.')
 farben=quelle['kanaele'];r=quelle['radius']
 fordere(type(r)==int and 4<=r<=16,'Einheitlichen Radius zwischen vier und 16 Bildpunkten wählen.')
 fordere(type(farben)==list and len(farben)==len(m['punkte']) and all(type(a)==str and a in ('Rot','Grün','Blau')for a in farben),'Den dokumentierten Farbkanal für jede Stelle angeben.')
 typ='image/png' if daten.startswith(b'\x89PNG')else 'image/jpeg'
 w,h=mass(daten,typ)
 fordere([w,h]==m['groesse'] and w*h<=1500000 and max(w,h)<=1200,'Bildmaße stimmen nicht mit der Lupe überein.')
 out=[]
 with Image.open(io.BytesIO(daten),formats=['JPEG','PNG']) as p:
  fordere(p.size==(w,h) and p.mode=='RGB' and getattr(p,'n_frames',1)==1 and (p.getexif().get(274,1)==1) and 'transparency' not in p.info,'Nur statische RGB-Einzelaufnahme in Originalorientierung.')
  p.load()
  for i,t in enumerate(m['punkte']):
   u,v=t['stelle'];x,y,b,d=m['feld']
   fordere(min(u-x,v-y,x+b-u-1,y+d-v-1)>=r,'Messgebiet ragt aus der tatsächlichen Ansicht.')
   werte=[]
   for radius in (r//2,r):
    n=(2*radius+1)**2
    punkte=[p.getpixel((u+dx,v+dy)) for dx in range(-radius,radius+1) for dy in range(-radius,radius+1)]
    mittel=[round(sum(q)/n,2)for q in zip(*punkte)]
    signal=mittel[('Rot','Grün','Blau').index(farben[i])]
    fordere(signal>=39 and signal-sorted(mittel)[1]>=24,'Zu schwaches, vermischtes oder falsch zugeordnetes Signal an Punkt '+str(i+1))
    werte.append(dict(radius=radius,pixel=n,rgb=mittel))
   out.append(dict(nr=i+1,ort=[u,v],signal=farben[i],fenster=werte))
 return dict(sha256=quelle['sha256'],stellen=out)

def stufe(m,frage,loesung,quelle,daten,*,einzelmotiv=False):
 beleg=protokoll(m,quelle,daten)
 kanal=[v['signal'] for v in beleg['stellen']]
 # Geprüfte Daten direkt übergeben. Sprachliche Änderungen im Player sind unabhängig.
 return lupe._bauen(m,frage,loesung,einzelmotiv=einzelmotiv,kanaele=kanal),beleg
