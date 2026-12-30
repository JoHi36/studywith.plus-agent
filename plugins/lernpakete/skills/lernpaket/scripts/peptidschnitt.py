"""Einzelner Schnitt an einem kurzen Modellpeptid mit eindeutiger Lehrbuchregel."""
from messband import wort,felder,fordere
from pathlib import Path
import json
namen='Gly Ala Val Leu Ile Phe Met Pro Trp Tyr Ser Thr Cys Asn Gln Glu Asp Arg Lys His'.split()
def pruefen(m):
 felder(m,'folge regel ziel kurz')
 f=m['folge'];r=m['regel'];z=m['ziel'];text=m['kurz']
 fordere(type(f)==list and 4<=len(f)<=5 and all(type(t)==str and t in namen for t in f),'Vier oder fünf Drei-Buchstaben-Codes in Richtung N nach C angeben.')
 fordere(type(r)==str and r in ('Trypsin','Chymotrypsin','Aminopeptidase','Carboxypeptidase A'),'Regel für einen einzelnen Modellschnitt wählen.')
 fordere(type(z)==int and 1<=z<len(f),'Der linke Rest legt die Schnittstelle fest.')
 wort(text,38)
 if r in ('Trypsin','Chymotrypsin'):
  vorher=('Lys','Arg')if r=='Trypsin'else('Tyr','Trp','Phe')
  moeglich=[i+1 for i,t in enumerate(f[:-1])if t in vorher]
  fordere(moeglich==[z] and f[z]!='Pro','Genau eine Zielstelle ohne nachfolgendes Prolin verwenden.')
  fordere(not (r=='Trypsin' and f[z-1] in ('Arg','Lys') and f[z] in ('Arg','Lys')),'Doppelbasische Folge vermeiden.')
 elif r=='Carboxypeptidase A':
  fordere(z==len(f)-1 and f[-1]in ('Leu','Phe','Tyr','Ile','Trp','Val') and f[-2]!='Pro','C-terminalen hydrophoben Rest ohne benachbartes Prolin wählen.')
 else:fordere(z==1 and 'Pro' not in f[:2],'Als Beispiel einen frei zugänglichen N-Terminus ohne Prolin wählen.')
 return dict(folge=f[:],kurz=text),dict(id='x',label='Trennung',kind='number',min=0,max=len(f)-1,step=1,start=0,expected=z)
def stufe(m,frage,loesung):
 d,reg=pruefen(m);wort(frage,180);wort(loesung,590)
 laden=lambda n:Path(__file__).with_name('szene').joinpath(n).read_text(encoding='utf-8')
 cfg=json.dumps(d,ensure_ascii=True,separators=(',',':'),allow_nan=False).replace('<',r'\u003c').replace('>',r'\u003e').replace('&',r'\u0026')
 text=laden('start.html')+'const cfg='+cfg+';\n'+laden('basis.js')+laden('antwortbild.js')+laden('peptidschnitt.js')+laden('end.js')
 return dict(shell='app',stage='large',play=True,question=frage,inputs=[reg],solution=loesung,app=text)
