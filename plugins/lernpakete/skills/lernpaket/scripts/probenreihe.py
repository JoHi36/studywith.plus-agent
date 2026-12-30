"""Eine horizontale Probenreihe auf einem Paketfoto. Im Messmodus gilt ausschließlich die vorgegebene Modellreihe."""
from lupe import vektor,wort,idbild,alias,ganz,felder,fordere,src,laden
from pathlib import Path
import math,json,argparse

def aufbereiten(m):
 felder(m,'asset groesse feld mitten bildalt kurz aufgabe')
 idbild(m['asset']);alt=wort(m['bildalt'],255);kurz=wort(m['kurz'],30)
 w,h=vektor(m['groesse'],2);x,y,b,d=vektor(m['feld'],4)
 fordere(160<=w<=4096 and 96<=h<=4096 and 0<=x and 0<=y and 160<=b<=w-x and 84<=d<=h-y and 1.65<=b/d<=3.9,'Ausschnitt einer waagerechten Reihe angeben.')
 a=m['mitten']
 fordere(type(a)==list and 2<=len(a)<=5,'Zwei bis fünf Anker in Originalpixeln angeben.')
 a=[ganz(u) for u in a]
 fordere(x+b*.075<=a[0] and a[-1]<=x+b*.925 and all(v-u>=b*.16 for u,v in zip(a,a[1:])),'Unterscheidbare Spalten in Bildreihenfolge verwenden.')
 n=len(a);q=m['aufgabe']
 fordere(type(q)==dict,'Art der Aufgabe fehlt.')
 art=q.get('art')
 if art=='sicht':
  felder(q,'art ziel')
  ziel=ganz(q['ziel']);fordere(1<=ziel<=n,'Bildbefund außerhalb der Reihe.')
  mess=None
 else:
  felder(q,'art groesse einheit werte grenze')
  fordere(art in ('erste-ueber','letzte-bis'),'Unbekannter Vergleich.')
  werte=q['werte'];fordere(type(werte)==list and len(werte)==n,'Pro Probe einen Modellwert angeben.')
  vals=[ganz(v) for v in werte];g=ganz(q['grenze'])
  fordere(0<=vals[0]<=g<vals[-1]<=999 and all(u<v for u,v in zip(vals,vals[1:])),'Steigende Modellwerte bis 999 und eine innere Grenze angeben.')
  ziel=sum(u<=g for u in vals)+int(art=='erste-ueber')
  mess=dict(groesse=wort(q['groesse'],10),einheit=wort(q['einheit'],7) if q['einheit']!="" else "",werte=vals)
 daten=dict(groesse=[w,h],feld=[x,y,b,d],mitten=[u-x for u in a],mess=mess,alt=alt,kurz=kurz)
 return daten,dict(id='x',label='Probe',kind='number',min=0,max=n,step=1,start=0,expected=ziel)

def stufe(m,frage,loesung):
 s,reg=aufbereiten(m);wort(frage,145);wort(loesung,590)
 load=lambda t:(src/t).read_text(encoding='utf-8')
 cfg=json.dumps(s,ensure_ascii=True,separators=(',',':'),allow_nan=False).replace('<',r'\u003c').replace('>',r'\u003e').replace('&',r'\u0026')
 bild=m['asset'];a=alias(bild)
 html=load('start.html')+'const cfg='+cfg+';\n'+load('basis.js')+load('antwortbild.js')+load('probenreihe.js').replace("plus.asset('reihe')","plus.asset('"+a+"')")+load('end.js')
 return dict(shell='app',stage='large',play=True,question=frage,inputs=[reg],solution=loesung,app=html,assets={a:bild})
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('auftrag',type=Path);p.add_argument('ausgabe',type=Path);a=p.parse_args()
 x=laden(a.auftrag);st=stufe(x['modell'],x['frage'],x['loesung'])
 a.ausgabe.mkdir(parents=True,exist_ok=False)
 (a.ausgabe/'Stufe.json').write_text(json.dumps(st,ensure_ascii=False),encoding='utf-8')
