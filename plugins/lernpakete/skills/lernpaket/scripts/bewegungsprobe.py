"""Am sichtbaren Ausschnitt prüfen, ob eine erwartete Bewegung tatsächlich zu sehen ist."""
from io import BytesIO
from math import ceil,floor
from urllib.parse import urlparse
from PIL import Image,ImageChops
from griffprobe import zahl

def fenster(box,rand,anzeige):
 if not isinstance(rand,(tuple,list)) or len(rand)!=4 or any(not zahl(v) or not 0<=v<=1 for v in rand):raise ValueError('Links, oben, rechts und unten relativ zur Lernfläche angeben')
 if not isinstance(box,dict) or any(not zahl(box.get(k)) for k in ('x','y','width','height')) or not isinstance(anzeige,dict) or any(not zahl(anzeige.get(k))for k in ('width','height')):raise ValueError('Geometrie oder Bildschirmgröße fehlt')
 if min(box['width'],box['height'])<=0:raise ValueError('Leere Zeichenfläche')
 x,y,u,v=[fn(box[k]+f*box[g])for f,k,g,fn in zip(rand,['x','y']*2,['width','height']*2,[ceil,ceil,floor,floor])]
 if x<0 or y<0 or u>anzeige['width'] or v>anzeige['height'] or u-x<8 or v-y<8 or (u-x)*(v-y)>500000:raise ValueError('Mindestens 8 Pixel je Seite, höchstens 500000 Pixel und vollständig im Sichtfeld')
 return dict(x=x,y=y,width=u-x,height=v-y)
def anteil(a,b,schwelle=24):
 if type(schwelle)!=int or not 1<=schwelle<=255:raise ValueError('Positive Farbdifferenz angeben')
 if a.mode!='RGB' or b.mode!='RGB' or a.size!=b.size or not 0<a.width*a.height<=500000:raise ValueError('Gleiche RGB-Bilder mit begrenzter Fläche erforderlich')
 r,g,bl=ImageChops.difference(a,b).split()
 h=ImageChops.lighter(ImageChops.lighter(r,g),bl).histogram()
 return sum(h[schwelle:])/(a.width*a.height)

def pruefe(hand,rand,bewegt=True,minimum=.01,maximum=.001,fest=True):
 """Drei Zeitpunkte am selben Ort. Bei reduzierter Bewegung bewusst eine ruhige Region wählen."""
 if type(bewegt)!=bool or type(fest)!=bool or not all(zahl(x)for x in (minimum,maximum)) or not 0<=maximum<minimum<=1:raise ValueError('Grenzen für Ruhe und Aktivität trennen')
 p=hand.p
 u=urlparse(p.url)
 if u.scheme!='file' and not (u.scheme in ('http','https') and u.hostname in ('localhost','127.0.0.1','::1')):raise ValueError('Nur an einer lokalen Testfassung einsetzen')
 f=fenster(hand.box(),rand,p.viewport_size)
 vorher=hand.werte()
 proben=[]
 for ms in (0,167,241):
  if ms:p.wait_for_timeout(ms)
  if fenster(hand.box(),rand,p.viewport_size)!=f or hand.werte()!=vorher:raise AssertionError('Während der Messung haben sich Lage oder Eingaben verändert')
  daten=p.screenshot(type='png',clip=f,scale='css',caret='hide',timeout=8000)
  with Image.open(BytesIO(daten))as bild:
   if bild.size!=(f['width'],f['height']):raise AssertionError('Bildmaß hat sich verändert')
   proben.append(bild.convert('RGB'))
 if hand.werte()!=vorher or fenster(hand.box(),rand,p.viewport_size)!=f:raise AssertionError('Eingaben oder Lage haben sich am Ende verändert')
 abstand=[anteil(a,b)for a,b in zip(proben,proben[1:])]
 ok=min(abstand)>=minimum if bewegt else max(abstand)<=maximum
 beleg=dict(aktiv=bewegt,fenster=f,bereiche=list(rand),minimum=minimum,maximum=maximum,differenz=abstand,ok=ok)
 if fest and not ok:raise AssertionError(beleg)
 return beleg
