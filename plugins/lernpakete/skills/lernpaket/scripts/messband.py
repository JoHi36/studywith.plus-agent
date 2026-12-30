"""Ein kleines, geschlossenes Datenformat für zwei Beobachtungen auf einer gemeinsamen Skala.
Erzeugt eine interaktive SWP-Stufe und ein transparentes Standbild. Benötigt nur Python 3."""
import json,re,math,base64,argparse,hashlib
from html import escape
from pathlib import Path
src=Path(__file__).resolve().with_name('szene')
def fordere(v,grund):
 if not v:raise ValueError(grund)
def felder(d,namen):
 fordere(type(d)==dict and set(d)==set(namen.split()),'Benötigte Felder '+namen)
def wort(s,laenge):
 fordere(type(s)==str and 0<len(s)<=laenge and s==s.strip() and s.isprintable() and not re.search(r'[<>{}\\]|(?:https?:|javascript:|data:|://)',s,re.I),'Nur kurzer Klartext mit bis zu '+str(laenge)+' Zeichen.')
 return s
def ganz(n):
 fordere(type(n)==int and -10000<=n<=10000,'Ganze Zahlen von −10000 bis 10000 verwenden.')
 return n
def kontrolliere(m):
 felder(m,'achse von bis teilung spuren legende anker schritt anfang ziel beschriftung einheit einzeln aufloesung')
 for n in ('von','bis','teilung','anker','schritt','anfang','ziel'):ganz(m[n])
 for n,u in [('achse',24),('beschriftung',26),('einheit',13),('einzeln',13),('aufloesung',33)]:wort(m[n],u)
 a=m['von'];b=m['bis'];d=m['teilung'];e=m['anker'];h=m['schritt']
 fordere(a<b and d>0 and (b-a)%d==0 and 2<=(b-a)//d<=7 and a<=e<b and h>0 and (b-e)%h==0 and 3<=(b-e)//h<=80,'Skala und Schrittweite prüfen.')
 fordere(max(len(str(a)),len(str(b)))<=4 and ((b-a)//d<=5 or max(len(str(a)),len(str(b)))<=2),'Zu viele Stellen für diese Achse.')
 fordere(m['ziel']!=m['anfang'] and all(0<=m[t]<=b-e and m[t]%h==0 for t in ('ziel','anfang')),'Der Zielwert muss erreichbar sein und sich vom Startwert unterscheiden.')
 fordere(type(m['legende'])==list and len(m['legende'])==2 and m['legende'][0]!=m['legende'][1],'Zwei unterschiedliche Endpunkte benennen.')
 for k in m['legende']:wort(k,16)
 sp=m['spuren']
 fordere(type(sp)==list and len(sp)==2,'Genau zwei Beobachtungen eingeben.')
 for r in sp:
  fordere(type(r)==list and len(r)==3,'Bezeichnung, Beginn und Ende angeben.')
  wort(r[0],26)
  fordere(a<=ganz(r[1])<ganz(r[2])<=b and (r[2]-r[1])*10>=(b-a),'Abschnitt außerhalb der Skala oder zu kurz.')
 fordere(sp[0][0]!=sp[1][0],'Spuren unterschiedlich benennen.')
 return m
def zeichnung(m):
 kontrolliere(m)
 # Beide Ausgaben beruhen auf denselben Geometrien und denselben semantischen Farbrollen.
 obj=[]
 def text(label,x,y,align='middle',c='ink',s=16,w=600):obj.append(['t',str(label),x,y,c,s,align,w])
 def strich(x,y,x2,y2,c,w=1.5,a=1):obj.append(['l',x,y,x2,y2,c,w,a])
 def punkt(x,y,c,raute=False):obj.append(['d' if raute else 'o',x,y,c])
 a=m['von'];b=m['bis']
 def X(i):return round(24+(i-a)*292/(b-a),2)
 for i in range(a,b+1,m['teilung']):
  x=X(i);strich(x,66,x,100,'ink',1,.15);strich(x,135,x,175,'ink',1,.15)
  strich(x,175,x,180,'ink',1.4,.65)
  text(i,x,196)
 strich(24,175,316,175,'ink',1.3,.64)
 text(m['achse'],170,219,'middle','ink',16)
 for i,t in enumerate(m['legende']):
  x=13+170*i
  punkt(x,14,'ink',i>0);text(t,x+13,14,'start','ink',15)
 for i,(l,u,v) in enumerate(m['spuren']):
  y=52+i*69;c='kalt' if not i else 'gruen'
  text(l,13,y,'start','ink',16,630)
  y+=25;strich(24,y,316,y,'ink',2.2,.23)
  strich(X(u),y,X(v),y,c,13,.18);strich(X(u),y,X(v),y,c,3.8,1)
  punkt(X(u),y,c);punkt(X(v),y,c,True)
 return obj
def abb(m):
 obj=zeichnung(m)
 farben={'ink':'var(--ds-figure-ink, #384755)','kalt':'var(--ds-figure-water, #2763ba)','gruen':'var(--ds-figure-protein, #00887b)'}
 alt=m['achse']+'. '+', '.join(m['legende'])+'. '+'. '.join(f'{k} von {a} bis {b}' for k,a,b in m['spuren'])+'.'
 return abbildung(obj,alt,farben)
def abbildung(obj,alt,farben):
 s=['<svg xmlns="http://www.w3.org/2000/svg" width="1020" height="702" viewBox="0 0 340 234" role="img" font-family="Outfit, sans-serif" stroke-linecap="round"><title>'+escape(alt)+'</title>']
 for typ,*z in obj:
  if typ=='t':
   n,x,y,c,g,a,w=z
   s.append(f'<text x="{x}" y="{y+5}" font-size="{g}" font-weight="{w}" text-anchor="{a}" fill="{farben[c]}">{escape(n)}</text>')
  elif typ=='l':
   x,y,u,v,c,g,a=z;s.append(f'<path d="M{x} {y}L{u} {v}" stroke="{farben[c]}" stroke-width="{g}" opacity="{a}"/>')
  else:
   x,y,c=z
   if typ=='d':s.append(f'<path d="M{x} {y-7}l7 7-7 7-7-7Z" fill="{farben[c]}"/>')
   else:s.append(f'<circle cx="{x}" cy="{y}" r="6" fill="{farben[c]}"/>')
 raw=(''.join(s)+'</svg>').encode()
 return dict(id=hashlib.sha256(raw).hexdigest(),type='image/svg+xml',data=base64.b64encode(raw).decode(),alt=alt,credit='Eigene schematische Darstellung. Datengrundlage siehe Aufgabenbelege.')
def stufe(m,frage,loesung):
 wort(frage,145);wort(loesung,380)
 obj=zeichnung(m)
 opts=dict(zeichen=obj,**{k:m[k] for k in ['von','bis','anker','einheit','einzeln','aufloesung','spuren','legende','achse']})
 # Niemals importierte Zeichenketten als Programmteile oder URLs einsetzen.
 kodiert=json.dumps(opts,ensure_ascii=True,separators=(',',':'),allow_nan=False).replace('<',r'\u003c').replace('>',r'\u003e').replace('&',r'\u0026')
 laden=lambda k:(src/k).read_text(encoding='utf-8')
 html=laden('start.html')+'const cfg='+kodiert+';\n'+laden('basis.js')+laden('messband.js')+laden('end.js')
 reg=dict(id='weite',kind='number',label=m['beschriftung'],min=0,max=m['bis']-m['anker'],step=m['schritt'],start=m['anfang'],expected=m['ziel'])
 return dict(shell='app',stage='large',play=True,question=frage,inputs=[reg],solution=loesung,app=html)
def laden(path):
 raw=path.read_bytes()
 fordere(len(raw)<16384,'Szenendatei zu lang.')
 def unique(fields):
  fordere(len(dict(fields))==len(fields),'Doppelter Schlüssel im Auftrag.')
  return dict(fields)
 a=json.loads(raw,object_pairs_hook=unique)
 felder(a,'modell frage loesung')
 return a
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('auftrag',type=Path);p.add_argument('ausgabe',type=Path)
 opt=p.parse_args();a=laden(opt.auftrag)
 b=stufe(a['modell'],a['frage'],a['loesung']);s=abb(a['modell'])
 opt.ausgabe.mkdir(parents=True,exist_ok=False)
 (opt.ausgabe/'Stufe.json').write_text(json.dumps(b,ensure_ascii=False))
 (opt.ausgabe/'Abbildung.svg').write_bytes(base64.b64decode(s['data']))
 (opt.ausgabe/'Medium.json').write_text(json.dumps(s,ensure_ascii=False))
