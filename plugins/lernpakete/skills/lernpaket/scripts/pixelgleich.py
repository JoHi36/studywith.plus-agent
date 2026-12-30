"""Vergleicht eine lokale 8-Bit-RGB-PNG mit einer verlustfreien WebP-Datei. Nur lesend, keine Netzzugriffe."""
import argparse,hashlib,io,json,struct,zlib
from pathlib import Path
from bildmass import mass

def pflicht(ok,grund):
 if not ok:raise ValueError(grund)

def pngkopf(b):
 pos=8;gesehen=set();n=0;phys=None
 while pos<len(b):
  n+=1
  pflicht(n<2048 and pos+12<=len(b),'Zu viele oder abgeschnittene PNG-Blöcke.')
  anzahl=struct.unpack_from('>I',b,pos)[0];art=b[pos+4:pos+8];ende=pos+8+anzahl
  pflicht(art in (b'IHDR',b'IDAT',b'IEND',b'pHYs',b'sRGB',b'bKGD',b'tIME') and ende+4<=len(b),'Zusatzdaten oder defekte PNG-Struktur. Separat prüfen.')
  pflicht(art==b'IDAT' or art not in gesehen,'Mehrdeutige Metadaten.')
  pflicht(zlib.crc32(b[pos+4:ende])==struct.unpack_from('>I',b,ende)[0],'PNG-Prüfsumme ungleich.')
  if art==b'IHDR':pflicht(anzahl==13 and b[pos+16:pos+18]==b'\x08\x02','Nur RGB mit 8 Bit je Kanal.')
  if art==b'bKGD':pflicht(anzahl==6 and max(b[pos+8:ende:2])==0,'Unbekannte Hintergrundangabe.')
  if art==b'tIME':pflicht(anzahl==7,'Unklare Zeitangabe.')
  if art==b'sRGB':pflicht(anzahl==1 and b[pos+8]<=3,'sRGB-Angabe unklar.')
  if art==b'pHYs':
   pflicht(anzahl==9,'Ungültige Auflösungsangabe.')
   x,y,e=struct.unpack_from('>IIB',b,pos+8)
   pflicht(min(x,y)>0 and e in (0,1) and (x==y or (e==1 and min(x,y)>=1000 and abs(x-y)==1)),'Abweichende Geometrie, separat prüfen.')
   phys=dict(x=x,y=y,einheit='Pixel je Meter' if e else 'Verhältnis')
  if art==b'IEND':pflicht(anzahl==0 and ende+4==len(b),'Daten hinter dem Bildende.')
  gesehen.add(art);pos=ende+4
 pflicht({b'IHDR',b'IDAT',b'IEND'}<=gesehen,'PNG unvollständig.')
 return phys

def vergleich(png,webp):
 pflicht(type(png)==bytes and 45<=len(png)<=8000000 and type(webp)==bytes and 25<=len(webp)<=400000,'Nur einzelne Bilder bis 8 MB als Quelle und bis 400 kB für das Paket.')
 wh=mass(png,'image/png')
 pflicht(max(wh)<=1200 and mass(webp,'image/webp')==wh,'Pixelmaße verschieden oder zu groß.')
 phys=pngkopf(png)
 pflicht(webp[12:16]==b'VP8L' and int.from_bytes(webp[4:8],'little')+8==len(webp),'Nur einzelne verlustfrei kodierte VP8L-Bilder.')
 n=int.from_bytes(webp[16:20],'little')
 pflicht(n+20+n%2==len(webp) and (n%2==0 or webp[-1]==0),'Zusatzdaten oder abgeschnittene WebP-Datei.')
 from PIL import Image
 def lesen(d,format):
  with Image.open(io.BytesIO(d),formats=[format])as im:
   pflicht(im.size==wh and im.mode=='RGB' and getattr(im,'n_frames',1)==1,'Nur RGB-Einzelbilder ohne Alpha.')
   return im.tobytes()
 a=lesen(png,'PNG');b=lesen(webp,'WEBP')
 pflicht(len(a)==wh[0]*wh[1]*3 and a==b,'Abweichende RGB-Werte, keine Freigabe über den verlustfreien Pfad.')
 datei=lambda d:dict(bytes=len(d),sha256=hashlib.sha256(d).hexdigest())
 return dict(breite=wh[0],hoehe=wh[1],aufloesungPNG=phys,hinweis='Prüft nur die Rasterwerte. Keine Bestätigung eines physischen Maßstabs.',rgb8=hashlib.sha256(a).hexdigest(),ursprung=datei(png),paketbild=datei(webp),unterschiedlicheBildpunkte=0)

def lese(p,maximum):
 pflicht(p.is_file() and not p.is_symlink() and p.stat().st_size<=maximum,'Reguläre lokale Datei innerhalb der Größenbegrenzung erwartet.')
 with p.open('rb') as f:return f.read(maximum+1)

if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__)
 p.add_argument('png',type=Path);p.add_argument('webp',type=Path);a=p.parse_args()
 print(json.dumps(vergleich(lese(a.png,8000000),lese(a.webp,400000)),indent=2))
