"""Drei gepaarte Messreihen mit neutraler Zeilenwahl. Erzeugt Stufe und Standbild aus denselben Koordinaten."""
from messband import wort,felder,ganz,fordere,abbildung,laden,src
import argparse,base64,json
from pathlib import Path
def pruefen(m):
 felder(m,'zeitpunkte messungen einheit von bis bereich kriterium ziel')
 a=ganz(m['von']);b=ganz(m['bis'])
 fordere(-999<=a<b<=999 and (b-a)%4==0,'Ganzzahlige Achse in vier gleichen Schritten verwenden.')
 t=m['zeitpunkte']
 fordere(type(t)==list and len(t)==2 and wort(t[0],10)!=wort(t[1],10),'Zwei verschiedene Zeitpunkte angeben.')
 wort(m['einheit'],6)
 r=m['bereich'];p=m['messungen']
 fordere(type(r)==list and len(r)==2 and a<=ganz(r[0])<ganz(r[1])<=b and 20*(r[1]-r[0])>=b-a,'Erkennbaren Referenzbereich innerhalb der Achse wählen.')
 fordere(type(p)==list and len(p)==3 and all(type(z)==list and len(z)==2 and all(a<=ganz(x)<=b for x in z) for z in p),'A, B und C brauchen je ein Wertepaar im Achsenbereich.')
 innen=lambda x:r[0]<=x<=r[1]
 # Die angegebene Lösung ist nur ein Gegencheck. Ausschließlich aus Messwerten werten.
 regeln={
  'eintritt':lambda u,v:int(not innen(u) and innen(v)),
  'austritt':lambda u,v:int(innen(u) and not innen(v)),
  'anstieg':lambda u,v:max(0,v-u),
  'abfall':lambda u,v:max(0,u-v),
  'wechsel':lambda u,v:int(u<r[0] and v>r[1] or v<r[0] and u>r[1])
 }
 k=wort(m['kriterium'],8)
 fordere(k in regeln,'Unbekanntes Kriterium.')
 punkte=[regeln[k](*z) for z in p]
 fordere(max(punkte)>0 and punkte.count(max(punkte))==1,'Keine eindeutige Lösung.')
 i=punkte.index(max(punkte))
 fordere(m['ziel']=='ABC'[i],'Geplante Lösung und Messwerte stimmen nicht überein.')
 return i+1
def zeichnung(m):
 pruefen(m)
 def x(v):return round(58+246*(v-m['von'])/(m['bis']-m['von']),2)
 def txt(s,u,v,c='ink',g=16,w=600):return ['t',str(s),u,v,c,g,'middle',w]
 def lin(x,y,u,v,c,d=1,a=1):return ['l',x,y,u,v,c,d,a]
 obj=[['o',21,15,'kalt'],txt(m['zeitpunkte'][0],91,15,'kalt'),['d',180,15,'gruen'],txt(m['zeitpunkte'][1],251,15,'gruen')]
 l,r=m['bereich'];xm=(x(l)+x(r))*.5
 obj.append(lin(xm,42,xm,163,'gruen',x(r)-x(l),.11))
 for k in [l,r]:obj.append(lin(x(k),35,x(k),169,'gruen',1.45,.75))
 for i,(u,v) in enumerate(m['messungen']):
  y=55+i*48
  obj.extend([txt('ABC'[i],21,y,'ink',17,700),lin(51,y,314,y,'ink',1.4,.25),lin(x(u),y-6,x(v),y+6,'ink',2.45,.88),['o',x(u),y-6,'kalt'],['d',x(v),y+6,'gruen']])
 for j in range(5):
  k=m['von']+(m['bis']-m['von'])*j//4
  obj.extend([lin(x(k),170,x(k),176,'ink',1.3),txt(k,x(k),190,'ink',15,510)])
 obj.append(txt('Bereich '+str(l)+' bis '+str(r)+' '+m['einheit'],170,221,'ink',15,640))
 return obj
def alt(m):
 a,b=m['zeitpunkte'];l,r=m['bereich']
 return a+' und '+b+' in '+m['einheit']+'. Bereich '+str(l)+' bis '+str(r)+'. '+'. '.join('ABC'[i]+' von '+str(u)+' auf '+str(v) for i,(u,v) in enumerate(m['messungen']))+'.'
def abb(m):
 obj=zeichnung(m)
 return abbildung(obj,alt(m),{'ink':'var(--ds-figure-ink, #384755)','kalt':'var(--ds-figure-water, #2763ba)','gruen':'var(--ds-figure-protein, #00887b)'})
def stufe(m,frage,loesung):
 wort(frage,145);wort(loesung,380)
 n=pruefen(m)
 opts=dict(zeichen=zeichnung(m),daten=m['messungen'],beschreibung=alt(m),einheit=m['einheit'])
 kodiert=json.dumps(opts,ensure_ascii=True,separators=(',',':'),allow_nan=False).replace('<',r'\u003c').replace('>',r'\u003e').replace('&',r'\u0026')
 text=lambda f:(src/f).read_text(encoding='utf-8')
 html=text('start.html')+'const cfg='+kodiert+';\n'+text('basis.js')+text('messpaar.js')+text('end.js')
 reg=dict(id='zeile',kind='number',label='Reihe',min=0,max=3,step=1,start=0,expected=n)
 return dict(shell='app',stage='large',play=True,question=frage,inputs=[reg],solution=loesung,app=html)
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('auftrag',type=Path);p.add_argument('ausgabe',type=Path)
 opt=p.parse_args();a=laden(opt.auftrag)
 b=stufe(a['modell'],a['frage'],a['loesung']);s=abb(a['modell'])
 opt.ausgabe.mkdir(parents=True,exist_ok=False)
 (opt.ausgabe/'Stufe.json').write_text(json.dumps(b,ensure_ascii=False))
 (opt.ausgabe/'Abbildung.svg').write_bytes(base64.b64decode(s['data']))
 (opt.ausgabe/'Medium.json').write_text(json.dumps(s,ensure_ascii=False))
