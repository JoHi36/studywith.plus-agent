"""Zwei unabhängige, lokale Rasteraufnahmen mit beweglichem Ausschnitt vergleichen."""
from lupe import vektor,wort,idbild,alias,ganz,felder,fordere,src,laden
from pathlib import Path
import json,argparse

def aufbereiten(m):
 felder(m,'bilder zeile ziel kurz')
 wort(m['zeile'],29);wort(m['kurz'],32)
 z=ganz(m['ziel']);fordere(z in (1,2),'Eine der beiden Aufnahmen wählen.')
 paar=m['bilder']
 fordere(type(paar)==list and len(paar)==2,'Genau zwei Bilder angeben.')
 daten=[];medien={}
 for eintrag in paar:
  felder(eintrag,'asset groesse feld bildalt')
  k=idbild(eintrag['asset']);name=alias(k)
  fordere(name not in medien,'Zwei unterschiedliche Bilddateien wählen.')
  medien[name]=k
  w,h=vektor(eintrag['groesse'],2)
  x,y,d=vektor(eintrag['feld'],3)
  fordere(120<=w<=8192 and 120<=h<=8192 and w*h<=18000000,'Bildabmessungen prüfen.')
  fordere(120<=d<=min(w,h) and 0<=x<=w-d and 0<=y<=h-d,'Quadratisches, ganz im Original liegendes Gesichtsfeld wählen.')
  wort(eintrag['bildalt'],395)
  daten.append(dict(groesse=[w,h],feld=[x,y,d],alt=eintrag['bildalt']))
 cfg=dict(zeile=m['zeile'],kurz=m['kurz'],bilder=daten)
 return cfg,dict(id='x',label='Bild',kind='number',min=0,max=2,step=1,start=0,expected=z),medien

def stufe(m,frage,loesung):
 s,reg,medien=aufbereiten(m);wort(frage,145);wort(loesung,590)
 load=lambda t:(src/t).read_text(encoding='utf-8')
 cfg=json.dumps(s,ensure_ascii=True,separators=(',',':'),allow_nan=False).replace('<',r'\u003c').replace('>',r'\u003e').replace('&',r'\u0026')
 js=load('doppelblick.js')
 for aliasname,schluessel in zip(medien,('links','rechts')):
  js=js.replace("plus.asset('"+schluessel+"')","plus.asset('"+aliasname+"')")
 html=load('start.html')+'const cfg='+cfg+';\n'+load('basis.js')+load('antwortbild.js')+js+load('end.js')
 return dict(shell='app',stage='large',play=True,question=frage,inputs=[reg],solution=loesung,app=html,assets=medien)

if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('auftrag',type=Path);p.add_argument('ausgabe',type=Path);a=p.parse_args()
 x=laden(a.auftrag);st=stufe(x['modell'],x['frage'],x['loesung'])
 a.ausgabe.mkdir(parents=True,exist_ok=False)
 (a.ausgabe/'Stufe.json').write_text(json.dumps(st,ensure_ascii=False),encoding='utf-8')
