"""Interaktive Längenmessung an einer kalibrierten Rasteraufnahme. Nur Daten, kein Code in der Vorgabe."""
from pathlib import Path
from fractions import Fraction
import argparse,json
from messband import wort,ganz,felder,fordere,laden
from lupe import vektor,idbild,alias
src=Path(__file__).resolve().with_name('szene')

def pruefen(m):
 felder(m,'asset groesse grenzen zeile unterkante skala einheit anker rand anteil maximal schritt toleranz anfang ansicht legende kurz beschreibung')
 idbild(m['asset'])
 w,h=vektor(m['groesse'],2)
 fordere(120<=w<=4096 and 96<=h<=4096 and w*h<=8000000,'Unpassende Abmessungen.')
 anker,rand,y,unten,mx,s,t,u=[ganz(m[k])for k in 'anker rand zeile unterkante maximal schritt toleranz anfang'.split()]
 a,b=vektor(m['grenzen'],2)
 fordere(0<=a<min(anker,rand)<max(anker,rand)<b<=w and b-a>=96,'Messgebiet oder Schenkel außerhalb des Bildes.')
 fordere(0<y<unten<=h and min(y,unten-y)*4>=b-a,'Zu wenig Bild oberhalb oder unterhalb der Messlinie.')
 balken,wert,breite=vektor(m['skala'],3)
 fordere(6<=balken<breite and 1<=wert<=9999,'Ungültiger Maßstab.')
 mass=Fraction(balken*w,breite)
 fordere(.075<=mass/(b-a)<=.305,'Maßstabsbalken für diesen Ausschnitt zu kurz oder zu lang.')
 richtung=1 if rand>anker else -1
 num,den=vektor(m['anteil'],2)
 fordere(1<=num<=1000 and 1<=den<=1000,'Anteil als positiven Bruch angeben.')
 fordere(s>=1 and mx%s==0 and 4<=mx//s<=170 and 0<=u<=mx and u%s==0 and 0<=t<=mx//8,'Skala anpassen.')
 exact=abs(rand-anker)*wert*Fraction(num,den)/mass
 ziel=s*round(exact/s)
 fordere(0<ziel<=mx and abs(ziel-exact)<=t and abs(ziel-u)>t and ziel>=t and ziel+t<=mx,'Messwert, Toleranz oder Start ungeeignet.')
 mark=anker+richtung*mx*mass/wert
 abstand=Fraction(b-a,20)
 fordere(a+abstand<=min(anker,mark,rand) and max(anker,mark,rand)<=b-abstand,'Die Griffe brauchen Abstand zum Rand.')
 fordere((2*t+s)*mass*240>=(b-a)*wert*2,'Im schmalen Bild ist die Zielbreite kleiner als zwei Pixel.')
 fordere(m['einheit']in ('nm','µm','mm','cm','m','ms','s') and type(m['einheit'])==str,'Unbekannte Einheit.')
 fordere(mx*4//wert<=50,'Zu viele Teilstriche.')
 d=dict(groesse=[w,h],grenzen=[a,b],zeile=y,unterkante=unten,mass=[float(mass),wert],anker=anker,richtung=richtung,einheit=m['einheit'],ansicht=wort(m['ansicht'],18),kurz=wort(m['kurz'],33),beschreibung=wort(m['beschreibung'],260))
 if num!=den:
  d.update(rand=rand,legende=wort(m['legende'],13))
 else:fordere(m['legende'] is None,'Ohne Vergleich keine zusätzliche Legende.')
 return d,dict(id='x',label='Messstrecke',kind='number',min=0,max=mx,step=s,start=u,expected=ziel,tolerance=t)

def stufe(m,frage,loesung,*,einzelmotiv=False):
 d,reg=pruefen(m);wort(frage,180);wort(loesung,590)
 load=lambda n:(src/n).read_text(encoding='utf-8')
 cfg=json.dumps(d,ensure_ascii=True,separators=(',',':'),allow_nan=False).replace('<',r'\u003c').replace('>',r'\u003e').replace('&',r'\u0026')
 text=load('start.html')+'const cfg='+cfg+';\n'+load('basis.js')+load('messschieber.js')+load('end.js')
 key='aufnahme' if einzelmotiv else alias(m['asset'])
 if not einzelmotiv:text=text.replace("plus.asset('aufnahme')","plus.asset('"+key+"')")
 return dict(shell='app',stage='large',play=True,question=frage,inputs=[reg],solution=loesung,app=text,assets={key:m['asset']})

if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('auftrag',type=Path);p.add_argument('ausgabe',type=Path);a=p.parse_args()
 x=laden(a.auftrag);felder(x,'modell frage loesung');s=stufe(x['modell'],x['frage'],x['loesung'])
 a.ausgabe.mkdir(parents=True,exist_ok=False)
 (a.ausgabe/'Stufe.json').write_text(json.dumps(s,ensure_ascii=False),encoding='utf-8')
