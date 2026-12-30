"""N-Glykosylierung und mucinartige O-GalNAc-Verknüpfung an einem kurzen Modellpeptid."""
from peptidschnitt import namen
from messband import wort,felder,fordere
from pathlib import Path
import json
def pruefen(m):
 felder(m,'folge art ziel kurz')
 f,a,z=m['folge'],m['art'],m['ziel']
 fordere(type(f)==list and 4<=len(f)<=6 and all(type(t)==str and t in namen for t in f),'Vier bis sechs Reste in N-C-Richtung wählen.')
 fordere(type(a)==str and a in ('N','O-GalNAc'),'Art der Glykosylierung prüfen.')
 fordere(type(z)==int and 1<=z<=len(f),'Positionen beginnen am N-Ende bei eins.')
 wort(m['kurz'],38)
 if a=='N':
  orte=[i+1 for i in range(len(f)-2) if f[i]=='Asn'and f[i+1]!='Pro'and f[i+2]in ('Ser','Thr')]
 else:orte=[i+1 for i,v in enumerate(f) if v in ('Ser','Thr')]
 fordere(orte==[z],'Genau eine passende Stelle im Ausschnitt vorsehen. Ein Motiv ist keine Belegungsgarantie.')
 return dict(folge=f[:],art=a,kurz=m['kurz']),dict(id='x',label='Rest',kind='number',min=0,max=len(f),step=1,start=0,expected=z)
def stufe(m,frage,loesung):
 d,reg=pruefen(m);wort(frage,180);wort(loesung,590)
 laden=lambda n:Path(__file__).with_name('szene').joinpath(n).read_text(encoding='utf-8')
 cfg=json.dumps(d,ensure_ascii=True,separators=(',',':'),allow_nan=False).replace('<',r'\u003c').replace('>',r'\u003e').replace('&',r'\u0026')
 text=laden('start.html')+'const cfg='+cfg+';\n'+laden('basis.js')+laden('antwortbild.js')+laden('glykan.js')+laden('end.js')
 return dict(shell='app',stage='large',play=True,question=frage,inputs=[reg],solution=loesung,app=text)
