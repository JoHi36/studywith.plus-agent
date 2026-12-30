"""Eine oder zwei Hill-Kurven aus reinen Daten. Stufe und SVG verwenden dieselbe Wertetabelle."""
from messband import src,fordere,felder,wort,ganz,laden,abbildung
import math,json,base64,argparse
from pathlib import Path
import operator
vergleiche={'gleich':operator.eq,'ab':operator.ge,'bis':operator.le,'unter':operator.lt,'über':operator.gt}
def dez(w):
 fordere(type(w) in (float,int) and 0<w<=1000 and math.isfinite(w) and w>=.01,'Positive endliche Zahl zwischen 0,01 und 1000 erforderlich.')
def wert(i,k,n):
 return 0 if i==0 else 100/(1+(k/i)**n)
def tabellen(m):
 felder(m,'achse einheit bis schritt teilung start kurven ziel')
 wort(m['achse'],16);wort(m['einheit'],8)
 for k in ('bis','teilung','start'):ganz(m[k])
 b,h,t,r=m['bis'],m['schritt'],m['teilung'],m['start']
 dez(h)
 fordere(h in (.1,.2,.5,1,2,5,10) and 0<b<=500 and 0<t<=b and b%t==0 and 2<=b//t<=6 and 8<=b/h<=180 and (b/h).is_integer() and (t/h).is_integer() and 0<=r<=b and (r/h).is_integer(),'Achse oder Raster ungeeignet.')
 kurven=m['kurven']
 fordere(type(kurven)==list and 1<=len(kurven)<=2,'Eine oder zwei Kurven angeben.')
 n=int(b/h);grid=[round(j*h,1) for j in range(n+1)];reihen=[]
 for c in kurven:
  felder(c,'name halb hill')
  wort(c['name'],7)
  p,q=c['halb'],c['hill'];dez(p);dez(q)
  fordere(.01<=p<=b and .5<=q<=6 and p>=h*2,'Halbwert oder Hill-Koeffizient ungeeignet.')
  reihen.append([wert(x,p,q) for x in grid])
 if len(kurven)==2:
  fordere(kurven[0]['name'].casefold()!=kurven[1]['name'].casefold() and max(abs(a-b) for a,b in zip(*reihen))>=4,'Kurven nicht ausreichend unterscheidbar.')
 z=m['ziel'];felder(z,'wahl pruefe')
 w=z['wahl'];fordere(w in ('einzig','kleinste','größte'),'Unbekannte Auswahl.')
 test=z['pruefe']
 fordere(type(test)==list and len(test)==len(kurven),'Eine Prüfung je Kurve.')
 for p in test:
  fordere(type(p)==list and len(p)==2 and type(p[0])==str and p[0] in vergleiche and type(p[1])==int and 0<p[1]<100,'Unzulässige Prozentbedingung.')
 def erfuellt(j,d):
  return all(vergleiche[k](round(row[j],d),s) for row,(k,s) in zip(reihen,test))
 def kandidaten(d):return [j for j in range(n+1) if erfuellt(j,d)]
 a=kandidaten(9)
 fordere(a and a==kandidaten(1),'Ablesung gerundet uneindeutig oder Ziel nicht erreichbar.')
 fordere(w!='einzig' or len(a)==1,'Mehrdeutige Antwort.')
 index=a[-1] if w=='größte' else a[0]
 fordere(index>0 and index<n and grid[index]!=r,'Die Lösung soll im Inneren der Skala und nicht am Start liegen.')
 return grid,[[round(v,5) for v in row] for row in reihen],index
def szene(m):
 grid,werte,index=tabellen(m)
 n=len(grid)-1
 punkte=[[[round(42+279*j/n,3),round(183-1.42*v,3)] for j,v in enumerate(r)] for r in werte]
 return dict(kurven=punkte,werte=[[round(v,1) for v in row] for row in werte],namen=[c['name'] for c in m['kurven']],achse=m['achse'],einheit=m['einheit'],bis=m['bis'],teilung=m['teilung'],schritt=m['schritt']),grid[index]
def abb(m):
 s,_=szene(m);obj=[]
 def lin(x,y,u,v,c='ink',st=1,a=.25):obj.append(['l',x,y,u,v,c,st,a])
 def text(n,x,y,c='ink',w=550,a='middle',z=15):obj.append(['t',str(n),x,y,c,z,a,w])
 for v in range(0,101,25):
  y=round(183-1.42*v,3);text(v,32,y,'ink',550,'end');lin(42,y,321,y,'ink',1.25,.44 if v==0 else .18)
 for v in range(0,s['bis']+1,s['teilung']):
  x=round(42+279*v/s['bis'],3);lin(x,41,x,183);text(v,x,199)
 text(s['achse']+' in '+s['einheit'],178,221)
 for i,r in enumerate(s['kurven']):
  c=['kalt','warm'][i];x=87+166*i if len(s['kurven'])==2 else 170
  text(s['namen'][i]+' in %',x+8,15,c,670)
  obj.append(['d' if i else 'o',x-54,15,c])
  for (u,v),(x,y) in zip(r,r[1:]):lin(u,v,x,y,c,3,1)
  for j in [round((len(r)-1)*z/5) for z in range(1,5)]:
   obj.append(['d' if i else 'o',*r[j],c])
 farben={'ink':'var(--ds-figure-ink, #384755)','kalt':'var(--ds-figure-water, #2763ba)','warm':'var(--ds-figure-gold, #a44704)'}
 alt='Sättigung in Prozent über '+s['achse']+' in '+s['einheit']+'. '+'. '.join(('Kreise für ' if not i else 'Rauten für ')+name for i,name in enumerate(s['namen']))+'.'
 return abbildung(obj,alt,farben)
def stufe(m,frage,loesung):
 wort(frage,145);wort(loesung,380)
 s,ziel=szene(m)
 if m['ziel']['wahl']!='einzig':
  s.update(richtung=1 if m['ziel']['wahl']=='größte' else -1,pruefe=m['ziel']['pruefe'])
 reg=dict(id='x',kind='number',label=m['achse'],min=0,max=m['bis'],step=m['schritt'],start=m['start'],expected=ziel)
 laden=lambda n:(src/n).read_text(encoding='utf-8')
 cfg=json.dumps(s,ensure_ascii=True,separators=(',',':'),allow_nan=False).replace('<',r'\u003c').replace('>',r'\u003e').replace('&',r'\u0026')
 html=laden('start.html')+'const cfg='+cfg+';\n'+laden('basis.js')+laden('saettigung.js')+laden('end.js')
 return dict(shell='app',stage='large',play=True,question=frage,inputs=[reg],solution=loesung,app=html)
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('auftrag',type=Path);p.add_argument('ausgabe',type=Path);o=p.parse_args()
 x=laden(o.auftrag);st=stufe(x['modell'],x['frage'],x['loesung']);bild=abb(x['modell'])
 o.ausgabe.mkdir(parents=True,exist_ok=False)
 (o.ausgabe/'Stufe.json').write_text(json.dumps(st,ensure_ascii=False))
 (o.ausgabe/'Abbildung.svg').write_bytes(base64.b64decode(bild['data']))
 (o.ausgabe/'Medium.json').write_text(json.dumps(bild,ensure_ascii=False))
