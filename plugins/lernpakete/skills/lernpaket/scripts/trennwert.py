"""Klassifikation durch eine verschiebbare Schwelle. Eindeutige Optimierungsaufträge statt manuell kopierter Zielwerte."""
import json,base64,hashlib,argparse
from pathlib import Path
from html import escape
from messband import wort,felder,ganz,fordere,laden
src=Path(__file__).resolve().with_name('szene')
def tabelle(m):
 felder(m,'gruppen daten regel vorgabe start')
 g=m['gruppen'];d=m['daten']
 fordere(type(g)==list and len(g)==2 and g[0]!=g[1],'Zwei unterschiedliche Gruppen benennen.')
 for name in g:wort(name,13)
 fordere(type(d)==list and len(d)==2 and all(type(r)==list for r in d) and 4<=len(d[0])==len(d[1])<=7,'Zwei gleich lange Reihen für vier bis sieben Klassen eingeben.')
 for r in d:
  fordere(all(0<=ganz(j)<=9 for j in r) and sum(r)>0,'Je Gruppe ein bis neun Personen pro belegter Klasse.')
 n=len(d[0]);f,h=d;v=ganz(m['vorgabe'])
 fordere(1<=ganz(m['start'])<=n,'Start außerhalb der Grenzwerte.')
 fordere((m['regel']=='alle' and v==100) or (m['regel']=='spezifisch' and 1<=v<=100) or (m['regel']=='folgen' and 1<=v<=10),'Regel und Vorgabe müssen zusammenpassen.')
 t=[]
 for j in range(n):
  tn=sum(f[:j]);fp=sum(f)-tn;fn=sum(h[:j]);tp=sum(h)-fn
  t.append(dict(grenze=j+1,tn=tn,fp=fp,fn=fn,tp=tp,kosten=fp+v*fn))
 if m['regel']=='alle':ziel=max(k['grenze'] for k in t if k['fn']==0)
 elif m['regel']=='spezifisch':
  valid=[k['grenze'] for k in t if k['tn']*100>=sum(f)*v]
  fordere(valid,'Spezifität nicht erreichbar.');ziel=min(valid)
 else:
  kosten=min(k['kosten'] for k in t);werte=[k['grenze'] for k in t if k['kosten']==kosten]
  fordere(len(werte)==1,'Das Minimum ist nicht eindeutig.');ziel=werte[0]
 fordere(ziel!=m['start'],'Die Anfangsposition gibt bereits die Lösung vor.')
 return t,ziel
def form(m):
 t,z=tabelle(m);d=m['daten'];n=len(t);anz=max(max(r) for r in d);u=304/n
 punkte=[]
 for g in range(2):
  for i,a in enumerate(d[g]):
   for j in range(a):
    punkte.append([round(18+u*(i+(.315 if not g else .685)),2),round(161-(j+.5)*119/anz,2),g,i+1])
 return dict(schritt=u,anzahl=n,maximum=anz,punkte=punkte)
def beschriftung(m):
 return 'Jeweils Häufigkeiten ab Stufe 1. '+' '.join(str(g)+' '+', '.join(map(str,n))+'.' for g,n in zip(m['gruppen'],m['daten']))
def abb(m):
 a=form(m)
 c=['var(--ds-figure-water, #2683bd)','var(--ds-figure-protein-b, #c2693b)']
 ink='var(--ds-figure-ink, #384755)'
 s=['<svg xmlns="http://www.w3.org/2000/svg" width="340" height="203" viewBox="0 0 340 203">']
 def label(w,x,y):s.append(f'<text x="{x}" y="{y}" text-anchor="middle" fill="{ink}" font-size="16" font-weight="570">{escape(str(w))}</text>')
 def mark(x,y,g):
  if g:s.append(f'<path d="M{x} {y-6}l6 6-6 6-6-6Z" fill="{c[g]}" stroke="{ink}" stroke-width="0.75"/>')
  else:s.append(f'<circle cx="{x}" cy="{y}" r="5.4" fill="{c[g]}" stroke="{ink}" stroke-width="0.75"/>')
 for i,w in enumerate(m['gruppen']):mark(18+167*i,16,i);label(w,90+166*i,22)
 for x,y,g,j in a['punkte']:mark(x,y,g)
 s.append(f'<path d="M18 166H322" stroke="{ink}" stroke-width="1.5"/>')
 for j in range(a['anzahl']):label(j+1,round(18+(j+.5)*a['schritt'],2),189)
 raw=(''.join(s)+'</svg>').encode()
 return dict(id=hashlib.sha256(raw).hexdigest(),type='image/svg+xml',data=base64.b64encode(raw).decode(),alt=beschriftung(m),credit='Eigene Darstellung. Datengrundlage siehe Aufgabenbelege.')
def stufe(m,frage,loesung):
 wort(frage,145);wort(loesung,380)
 ta,z=tabelle(m);opts={**form(m),'gruppen':m['gruppen'],'regel':m['regel'],'vorgabe':m['vorgabe'],'info':beschriftung(m)}
 data=json.dumps(opts,ensure_ascii=True,separators=(',',':'),allow_nan=False).replace('<',r'\u003c').replace('>',r'\u003e').replace('&',r'\u0026')
 n=lambda file:(src/file).read_text(encoding='utf-8')
 html=n('start.html')+'const cfg='+data+';\n'+n('basis.js')+n('trennwert.js')+n('end.js')
 reg=dict(id='schwelle',kind='number',label='Positiv ab Stufe',min=1,max=len(ta),step=1,start=m['start'],expected=z)
 return dict(shell='app',stage='large',play=True,question=frage,inputs=[reg],solution=loesung,app=html)
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('auftrag',type=Path);p.add_argument('ausgabe',type=Path)
 opt=p.parse_args();a=laden(opt.auftrag);m=a['modell']
 b=stufe(m,a['frage'],a['loesung']);s=abb(m);t,z=tabelle(m)
 opt.ausgabe.mkdir(parents=True,exist_ok=False)
 for name,x in [('Stufe',b),('Medium',s),('Vergleich',dict(tabelle=t,ziel=z))]:
  (opt.ausgabe/(name+'.json')).write_text(json.dumps(x,ensure_ascii=False))
 (opt.ausgabe/'Abbildung.svg').write_bytes(base64.b64decode(s['data']))
