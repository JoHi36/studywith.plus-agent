"""Prüfstellen oder unterbrechbare Wege auf einer als Bild geprüften Paketaufnahme.
Die Wege zeigen Erreichbarkeit. Sie berechnen keine tatsächliche Aktivität oder Laufzeit."""
from lupe import alias,idbild,vektor,wort,ganz,felder,fordere,src,laden
from pathlib import Path
import math,json,argparse
def erreichbar(zahl,kanten,sperre):
 # Unabhängig vom JS-Verfahren per Fixpunkt prüfen.
 z={0}
 while True:
  alt=len(z)
  z.update(b for i,(a,b,_)in enumerate(kanten,1) if i!=sperre and a in z)
  if len(z)==alt:break
 return [i in z for i in range(1,zahl)]
def pruefen(m):
 felder(m,'asset groesse bildalt motiv zonen start wege art ziel kurz')
 idbild(m['asset']);alt=wort(m['bildalt'],255);kurz=wort(m['kurz'],29)
 w,h=vektor(m['groesse'],2)
 fordere(180<=w<=1800 and 140<=h<=1800 and w*h<=1800000 and 1.08<=w/h<=1.69,'Querformat der Aufnahme prüfen.')
 def ort(p):
  x,y=vektor(p,2);fordere(0<=x<w and 0<=y<h,'Position liegt außerhalb der Aufnahme.')
  return [x,y]
 z=m['zonen'];k=m['wege'];s=m['art']
 fordere(type(z)==list and 2<=len(z)<=5,'Zwei bis fünf Zielgebiete angeben.')
 fordere(s in ('Ort','Weg','Muster'),'Aufgabe Ort, Weg oder Muster angeben.')
 t=[ort(m['start'])];namen=[];hinweise=[]
 for a in z:
  felder(a,'name ort alt')
  namen.append(wort(a['name'],5));hinweise.append(wort(a['alt'],88));t.append(ort(a['ort']))
 fordere(len(set(namen))==len(namen) and len(set(hinweise))==len(hinweise),'Unterscheidbare Stellen und Beschreibungen angeben.')
 fordere(sum(map(len,namen))<=14,'Kürzere Bezeichnungen für das Ergebnis wählen.')
 fordere(type(k)==list and (len(k)==0 if s=='Ort' else 2<=len(k)<=6),'Bei Ortswahl keine Wege, sonst zwei bis sechs.')
 schalter=[];linien=[];verbindungen=set()
 for i,r in enumerate(k,1):
  felder(r,'von nach bogen')
  a=ganz(r['von']);b=ganz(r['nach']);c=ort(r['bogen'])
  fordere(0<=a<len(t) and 1<=b<len(t) and a!=b and (a,b)not in verbindungen,'Unzulässige oder doppelte Verbindung.')
  verbindungen.add((a,b));linien.append([a,b,c])
  schalter.append([(t[a][j]+2*c[j]+t[b][j])/4 for j in (0,1)])
 if k:fordere(all(erreichbar(len(t),linien,0)),'Nicht alle Gebiete können erreicht werden.')
 # Konservative mobile Mindestabstände auf einer 228 × 175 CSS-Pixel großen Bildfläche.
 sk=min(228/w,175/h)
 marken=schalter if k else t[1:]
 for i,a in enumerate(marken):
  fordere(all(math.dist(a,b)*sk>=40 for b in marken[:i]),'Berührungsziele stehen zu dicht.')
 for i,p in enumerate(t[1:]+schalter):
  x,y=p
  fordere(min(x,w-x,y,h-y)*sk>=14,'Markierung am Rand.')
  fordere(all(math.dist(p,q)*sk>=29 for q in (t[1:]+schalter)[:i]),'Beschriftungen überlagern sich.')
 if s=='Muster':
  v=m['ziel'];fordere(type(v)==list and len(v)==len(z) and all(type(a)==bool for a in v),'Erreichbarkeit als Wahrheitswerte angeben.')
  auswahl=[i for i in range(len(k)+1)if erreichbar(len(t),linien,i)==v]
  fordere(len(auswahl)==1 and auswahl[0]>0,'Der Eingriff muss eindeutig und wirksam sein.')
  ziel=auswahl[0]
 else:
  ziel=ganz(m['ziel']);fordere(1<=ziel<=len(marken),'Zielnummer nicht vorhanden.')
 return dict(g=[w,h],orte=t,kurz=kurz,motiv=wort(m['motiv'],30),bildalt=alt,namen=namen,hinweise=hinweise,griffe=marken,linien=linien),ziel
def stufe(m,frage,loesung):
 s,ziel=pruefen(m);wort(frage,180);wort(loesung,590)
 load=lambda n:(src/n).read_text(encoding='utf-8')
 cfg=json.dumps(s,ensure_ascii=True,separators=(',',':'),allow_nan=False).replace('<',r'\u003c').replace('>',r'\u003e').replace('&',r'\u0026')
 reg=dict(id='x',label='Sperre' if s['linien']else 'Punkt',kind='number',min=0,max=len(s['griffe']),step=1,start=0,expected=ziel)
 medium=alias(m['asset'])
 js=load('impulsbild.js').replace("plus.asset('befund')","plus.asset('"+medium+"')")
 html=load('start.html')+'const cfg='+cfg+';\n'+load('basis.js')+load('antwortbild.js')+load('durchgang.js')+js+load('end.js')
 return dict(shell='app',stage='large',play=True,question=frage,inputs=[reg],solution=loesung,app=html,assets={medium:m['asset']})
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('auftrag',type=Path);p.add_argument('ausgabe',type=Path);a=p.parse_args()
 x=laden(a.auftrag);st=stufe(x['modell'],x['frage'],x['loesung'])
 a.ausgabe.mkdir(parents=True,exist_ok=False)
 (a.ausgabe/'Stufe.json').write_text(json.dumps(st,ensure_ascii=False),encoding='utf-8')
