"""Interaktiver Bildbefund aus geprüftem Rasterbild, Prüfstellen und versetzten Ziffern.
Die Koordinaten beziehen sich auf das volle Bild, nicht auf die Bildschirmbreite."""
import argparse,base64,hashlib,json,math,re
from pathlib import Path
from messband import wort,ganz,felder,fordere,laden
src=Path(__file__).resolve().with_name('szene')
def idbild(k):
 fordere(type(k)==str and bool(re.fullmatch('[a-z][a-z0-9-]{0,62}',k)),'Bildkennung in Kleinbuchstaben, keine Pfade oder URLs.')
 return k
def vektor(q,n):
 fordere(type(q)==list and len(q)==n,'Unvollständige Koordinaten.')
 return [ganz(v) for v in q]
def pruefen(m):
 fordere(type(m)==dict,'Bilddaten als Objekt erwartet.')
 deckend=m.get('deckend',False)
 fordere(type(deckend)==bool,'Vorhandene Deckkraft nur per boolescher Angabe verstärken.')
 felder(m,'asset groesse feld punkte start radius ziel kurz bildalt loesungsbild loesungsort helligkeit'+(' deckend' if 'deckend' in m else '')+(' reihe' if 'reihe' in m else ''))
 bild=idbild(m['asset']);alt=wort(m['bildalt'],255);kurz=wort(m['kurz'],33)
 w,h=vektor(m['groesse'],2)
 fordere(96<=w<=4096 and 96<=h<=4096 and w*h<=8000000,'Unpassende Bildabmessungen.')
 fordere(not deckend or w*h<=1500000,'Die Deckkraft nur bei Bildern bis 1,5 Megapixel verstärken.')
 x,y,b,d=vektor(m['feld'],4)
 xx,yy=vektor(m['loesungsort'],2)
 fordere(0<=min(x,xx) and 0<=min(y,yy) and 96<=b<=w-max(x,xx) and 96<=d<=h-max(y,yy) and .50<=b/d<=1.65,'Bildausschnitt außerhalb der Abbildung oder ungeeignetes Format.')
 if m['loesungsbild'] is not None:idbild(m['loesungsbild'])
 fordere(m['loesungsbild']!=bild,'Für eine Verschiebung auf demselben Bild als Lösungsbild null angeben.')
 punkte=m['punkte'];fordere(type(punkte)==list and 2<=len(punkte)<=5,'Zwei bis fünf unterscheidbare Stellen angeben.')
 ziel=ganz(m['ziel']);fordere(1<=ziel<=len(punkte),'Ungültige Prüfposition.')
 licht=ganz(m['helligkeit']);fordere(100<=licht<=200,'Helligkeit in Prozent, nur für die Lupe.')
 radius=ganz(m['radius']);fordere(.06*min(b,d)<=radius<=.35*min(b,d),'Ausschnitt der Lupe unpassend.')
 punkt=lambda u,v,r: x+r<=u<=x+b-r and y+r<=v<=y+d-r
 u0,v0=vektor(m['start'],2);fordere(punkt(u0,v0,0),'Start außerhalb des Ausschnitts.')
 liste=[];marken=[]
 q=min(165/b,148/d)
 for p in punkte:
  felder(p,'stelle nummer alt')
  u,v=vektor(p['stelle'],2);a,t=vektor(p['nummer'],2)
  fordere(punkt(u,v,4/q) and punkt(a,t,11/q),'Punkt oder Nummer zu dicht am Bildrand.')
  fordere(math.hypot(u-a,v-t)*q>=15,'Ziffer verdeckt die Prüfposition.')
  for i,j,c,k in marken:
   fordere(math.hypot(c-a,k-t)*q>=23,'Ziffern stehen zu eng.')
   fordere(math.hypot(i-u,j-v)*q>=13,'Prüfstellen nicht unterscheidbar.')
   fordere(min(math.hypot(i-a,j-t),math.hypot(u-c,v-k))*q>=16,'Ziffer verdeckt eine andere Stelle.')
  marken.append((u,v,a,t))
  liste.append([u-x,v-y,wort(p['alt'],100),a-x,t-y])
 fordere(len(set(z[2] for z in liste))==len(liste),'Stellen unterschiedlich beschreiben.')
 extra={}
 if 'reihe' in m:
  reihe=m['reihe']
  fordere(m['loesungsbild'] is None and (x,y)==(xx,yy),'Vergleichsstellen nur auf demselben Ausschnitt zeigen.')
  fordere(type(reihe)==list and 2<=len(reihe)<=10,'Zwei bis zehn Vergleichsstellen angeben.')
  extra['reihe']=[];getroffen=[]
  for e in reihe:
   u,v,rx,ry=vektor(e,4)
   fordere(min(rx,ry)*q>=5 and max(rx,ry)<=.25*min(b,d) and max(rx,ry)<=3*min(rx,ry),'Ungeeignete Größe der Vergleichsstelle.')
   fordere(x+rx<=u<=x+b-rx and y+ry<=v<=y+d-ry,'Vergleichsstelle ragt aus dem Bild.')
   for a,c,r,s in extra['reihe']:
    fordere(abs(a+x-u)>=r+rx or abs(c+y-v)>=s+ry,'Vergleichsstellen nicht trennbar.')
   extra['reihe'].append([u-x,v-y,rx,ry])
   for i,(px,py,nx,ny) in enumerate(marken,1):
    if ((u-px)/rx)**2+((v-py)/ry)**2<=1:getroffen.append(i)
    fordere(math.hypot(max(0,abs(nx-u)-rx),max(0,abs(ny-v)-ry))*q>=8,'Nummer verdeckt die Vergleichsstelle.')
  fordere(getroffen==[ziel],'Genau die Zielstelle muss in der Reihe liegen.')
 return dict(**extra,deckend=deckend,groesse=[w,h],feld=[x,y,b,d],zielgebiet=[xx,yy,b,d],bildpunkte=liste,bildalt=alt,kurz=kurz,startpunkt=[u0-x,v0-y],radius=radius,belichtung=licht/100,aufloesungsbild=m['loesungsbild'] is not None)
def alias(name):
 return 'bild'+hashlib.sha256(idbild(name).encode('ascii')).hexdigest()[:16]
def stufe(m,frage,loesung,*,einzelmotiv=False):
 return _bauen(m,frage,loesung,einzelmotiv=einzelmotiv)
def _bauen(m,frage,loesung,*,einzelmotiv=False,kanaele=None):
 s=pruefen(m);wort(frage,180);wort(loesung,590)
 if kanaele is not None:
  fordere(type(kanaele)==list and len(kanaele)==len(m['punkte']) and all(c in ('Rot','Grün','Blau')for c in kanaele),'Für jede Stelle genau einen bestätigten Kanal angeben.')
  s['kanaele']=list(kanaele)
 load=lambda n:(src/n).read_text(encoding='utf-8')
 cfg=json.dumps(s,ensure_ascii=True,separators=(',',':'),allow_nan=False).replace('<',r'\u003c').replace('>',r'\u003e').replace('&',r'\u0026')
 reg=dict(id='x',label='Befund',kind='number',min=0,max=len(m['punkte']),step=1,start=0,expected=m['ziel'])
 a={'befund':m['asset']}
 if m['loesungsbild'] is not None:a['loesung']=m['loesungsbild']
 html=load('start.html')+'const cfg='+cfg+';\n'+load('basis.js')+load('antwortbild.js')+load('lupe.js')+load('end.js')
 if not einzelmotiv:
  # Der Player vereinigt die Zuordnungen in einem Fragment. Pro Bild ein eigener Name.
  for key,motiv in a.items():html=html.replace("plus.asset('"+key+"')","plus.asset('"+alias(motiv)+"')")
  a={alias(motiv):motiv for motiv in a.values()}
 return dict(shell='app',stage='large',play=True,question=frage,inputs=[reg],solution=loesung,app=html,assets=a)
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('auftrag',type=Path);p.add_argument('ausgabe',type=Path);a=p.parse_args()
 x=laden(a.auftrag);st=stufe(x['modell'],x['frage'],x['loesung'])
 a.ausgabe.mkdir(parents=True,exist_ok=False)
 (a.ausgabe/'Stufe.json').write_text(json.dumps(st,ensure_ascii=False),encoding='utf-8')
