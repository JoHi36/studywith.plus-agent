"""Fachliche Bildaussage über unabhängige Messpunkte am sichtbaren lokalen Spieler prüfen."""
from io import BytesIO
from statistics import median
from urllib.parse import urlparse
import math
from PIL import Image
from griffprobe import zahl
from bewegungsprobe import fenster

def messen(bild,gruppen,erwartet,*,kanal,schwelle,abstand=8,dunkel=False):
 """Je Messgruppe eine binäre Entscheidung. Absolute Pixelgruppen nie aus einer Musterlösung ablesen."""
 if not isinstance(bild,Image.Image) or bild.mode!='RGB' or min(bild.size)<8 or bild.width*bild.height>500000:raise ValueError('Ein einzelnes RGB-Bild zwischen 8 × 8 und 500000 Pixeln verwenden')
 if type(gruppen) not in (tuple,list) or not 1<=len(gruppen)<=16:raise ValueError('Eine bis 16 Messgruppen angeben')
 if type(erwartet)!=str or len(erwartet)!=len(gruppen) or not set(erwartet)<=set('01'):raise ValueError('Pro Gruppe genau eine fachlich hergeleitete Null oder Eins angeben')
 if type(kanal)!=str or kanal not in ('Rot','Grün','Blau','Farbspanne'):raise ValueError('Rot, Grün, Blau oder Farbspanne wählen')
 if type(schwelle)!=int or type(abstand)!=int or not 1<=abstand<=min(schwelle,255-schwelle) or type(dunkel)!=bool:raise ValueError('Auf beiden Seiten der Schwelle eine positive Sicherheitsmarge freihalten')
 daten=[];bereits=set()
 for gruppe in gruppen:
  if type(gruppe) not in (tuple,list) or not 3<=len(gruppe)<=128:raise ValueError('Je Gruppe 3 bis 128 voneinander unabhängige Messpunkte setzen')
  pixel=set()
  for p in gruppe:
   if type(p) not in (tuple,list)or len(p)!=2 or not all(zahl(u) and 0<=u<1 for u in p):raise ValueError('Relativ zur Bildfläche messen, von null bis unter eins')
   pixel.add((math.floor(bild.width*p[0]),math.floor(bild.height*p[1])))
  if len(pixel)<3 or bereits.intersection(pixel):raise ValueError('Die Messbereiche müssen sich im gerenderten Bild unterscheiden')
  bereits.update(pixel)
  farben=[bild.getpixel(q) for q in pixel]
  werte=[max(z)-min(z) if kanal=='Farbspanne' else z[('Rot','Grün','Blau').index(kanal)] for z in farben]
  mitte=median(werte);trennscharf=abs(mitte-schwelle)>=abstand
  daten.append(dict(punkte=len(pixel),median=mitte,sicher=trennscharf,merkmal=int(mitte<schwelle if dunkel else mitte>schwelle) if trennscharf else None))
 ist=''.join('?' if z['merkmal'] is None else str(z['merkmal'])for z in daten)
 return dict(kanal=kanal,schwelle=schwelle,abstand=abstand,dunkel=dunkel,breite=bild.width,hoehe=bild.height,gruppen=daten,erwartet=erwartet,beobachtet=ist,ok=ist==erwartet)

def pruefe(hand,gruppen,erwartet,*,kanal,schwelle,abstand=8,dunkel=False,fest=True):
 """Bildschirmpixel erfassen. Der Test ruft keinen Autorencode auf und ändert keinen Messwert."""
 if type(fest)!=bool:raise ValueError('Prüfverhalten ausdrücklich als booleschen Wert angeben')
 p=hand.p
 u=urlparse(p.url)
 if u.scheme!='file' and not (u.scheme in ('http','https') and u.hostname in ('localhost','127.0.0.1','::1')):raise ValueError('Ausschließlich lokaler Prüfstand')
 bereich=lambda:fenster(hand.box(),(0,0,1,1),p.viewport_size)
 vorher=hand.werte();ort=bereich()
 daten=p.screenshot(type='png',clip=ort,scale='css',caret='hide',timeout=9000)
 if vorher!=hand.werte() or ort!=bereich():raise AssertionError('Eingaben oder Bildlage haben sich während der Aufnahme verändert')
 with Image.open(BytesIO(daten))as bild:
  if bild.size!=(ort['width'],ort['height']):raise AssertionError('Bildmaße haben sich geändert')
  beleg=messen(bild.convert('RGB'),gruppen,erwartet,kanal=kanal,schwelle=schwelle,abstand=abstand,dunkel=dunkel)
 beleg.update(fenster=ort,eingaben=vorher)
 if fest and not beleg['ok']:raise AssertionError(beleg)
 return beleg
