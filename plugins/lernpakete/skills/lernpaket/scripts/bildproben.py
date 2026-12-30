"""Messfelder am Originalbild erzeugen und mit den Datenzeilen aller drei Mini-App-Stufen vergleichen.
Kein Netzwerk, keine Ausführung von Modellcode. Nur arithmetische Mittel von RGB- oder Grau-Codewerten.
"""
import base64,binascii,hashlib,io,json,re
from bildmass import mass
from messband import fordere

def _name(w):
 fordere(type(w)==str and re.fullmatch('[a-zA-Z][a-zA-Z0-9_]{0,47}',w),'Einfache Bezeichnung angeben.')
 return w

def messen(daten,sha256,orte,*,radius,kanal='Mittel',name='bildwerte'):
 """Ein Punkt ist [x,y]. Die Liste darf bis zu vierfach geschachtelt sein. (0,0) liegt links oben."""
 from PIL import Image
 _name(name)
 fordere(type(daten)==bytes and 24<=len(daten)<=400000 and hashlib.sha256(daten).hexdigest()==sha256,'Original und erwarteter Bildhash stimmen nicht überein.')
 fordere(type(radius)==int and 0<=radius<=20 and kanal in ('Mittel','Rot','Grün','Blau'),'Radius oder Kanal ungültig.')
 typ='image/png' if daten.startswith(b'\x89PNG')else 'image/jpeg'
 w,h=mass(daten,typ)
 if typ=='image/png':fordere(len(daten)>=26 and daten[24]==8 and daten[25]in (0,2),'Nur PNG mit 8 Bit je Kanal und ohne Palette.')
 fordere(1<=min(w,h)<=max(w,h)<=1200 and w*h<=1440000,'Zu große oder leere Aufnahme.')
 fordere(type(orte)==list and 0<len(orte)<=256 and type(orte[0])==list,'Mindestens einen Messort in einer Liste angeben.')
 messungen=[];zweige=0
 with Image.open(io.BytesIO(daten),formats=['JPEG','PNG'])as p:
  fordere(p.size==(w,h) and p.format==('PNG' if typ=='image/png'else 'JPEG') and p.mode in ('L','RGB') and getattr(p,'n_frames',1)==1 and p.getexif().get(274,1)==1 and 'transparency'not in p.info,'Nur statische RGB- oder Grauwertaufnahmen ohne Drehung und Transparenz.')
  fordere(kanal=='Mittel' or p.mode=='RGB','Farbauswahl verlangt eine RGB-Aufnahme.')
  p.load()
  def auswerten(t,tiefe=0):
   nonlocal zweige
   zweige+=1
   fordere(zweige<=1024 and tiefe<=4 and type(t)==list and 1<=len(t)<=256,'Zu viele oder unzulässige Messfelder.')
   if type(t[0])==list:return [auswerten(q,tiefe+1)for q in t]
   fordere(len(messungen)<256 and len(t)==2 and all(type(i)==int for i in t),'Pro Messung genau zwei ganzzahlige Koordinaten angeben.')
   x,y=t;r=radius
   fordere(r<=x<w-r and r<=y<h-r,'Das Messfeld überschreitet den Bildrand.')
   n=(2*r+1)**2
   summen=[0,0,0] if p.mode=='RGB'else [0]
   for j in range(y-r,y+r+1):
    for i in range(x-r,x+r+1):
     v=p.getpixel((i,j))
     if p.mode=='L':summen[0]+=v
     else:
      for a in range(3):summen[a]+=v[a]
   if kanal=='Mittel':zaehler,teiler=sum(summen),len(summen)*n
   else:zaehler,teiler=summen[('Rot','Grün','Blau').index(kanal)],n
   wert=round(zaehler/teiler)
   messungen.append(dict(x=x,y=y,pixel=n,summe=zaehler,teiler=teiler,wert=wert))
   return [x,y,wert]
  tabelle=auswerten(orte)
 zeile='const '+name+'='+json.dumps(tabelle,separators=(',',':'))+';'
 return dict(sha256=sha256,groesse=[w,h],typ=typ,kanal=kanal,radius=radius,proben=messungen,tabelle=tabelle,zeile=zeile)

def abgleich(paket,aufgabe,bindung,sha256,orte,*,radius,kanal='Mittel',name='bildwerte'):
 """Die geprüfte Datenzeile muss unverändert in jeder der drei Stufen stehen. Zusätzlich das Verhalten im Player prüfen."""
 _name(name)
 def finde(d,k):
  a=paket.get(d) if type(paket)==dict else None
  fordere(type(a)==list and type(k)==str and 1<=len(k)<=180 and all(type(x)==dict for x in a),'Tabelle oder Kennung fehlt.')
  treffer=[x for x in a if x.get('id')==k]
  fordere(len(treffer)==1,'Kennung fehlt oder ist nicht eindeutig.')
  return treffer[0]
 f=finde('fragments',aufgabe);v=f.get('stufen')
 fordere(type(v)==list and len(v)==2 and type(bindung)==str and 0<len(bindung)<=128,'Genau drei Mini-App-Stufen und ein Bildschlüssel erforderlich.')
 ziel=None
 for i,s in enumerate([f,*v]):
  fordere(type(s)==dict and s.get('shell')=='app' and type(s.get('assets'))==dict and type(s.get('app'))==str and len(s['app'])<=400000,'Mini-App oder eigene Bildbindung fehlt.')
  a=s['assets'].get(bindung)
  if i==0:
   ziel=a;m=finde('assets',a);roh=m.get('data')
   fordere(type(roh)==str and 0<len(roh)<=533336,'Fehlende oder übergroße Bilddaten.')
   try:d=base64.b64decode(roh,validate=True)
   except (ValueError,binascii.Error):raise ValueError('Ungültige Bildkodierung.') from None
   fordere(base64.b64encode(d).decode('ascii')==roh,'Bildkodierung mehrdeutig.')
   b=messen(d,sha256,orte,radius=radius,kanal=kanal,name=name)
   fordere(m.get('type')==b['typ'],'Medientyp widerspricht Bilddatei.')
  fordere(ziel==a,'Andere Aufnahme in Stufe '+str(i+1))
  zeilen=s['app'].splitlines()
  fordere(zeilen.count(b['zeile'])==1 and sum(z.lstrip().startswith('const '+name+'=')for z in zeilen)==1,'Bildwerte neu erzeugen für Stufe '+str(i+1))
 return dict(aufgabe=aufgabe,bindung=bindung,asset=ziel,stufen=3,**b)
