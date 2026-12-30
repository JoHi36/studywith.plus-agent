"""Prüft einen kanonischen DNA-Doppelstrang aus vorhandenen lokalen PDB-Daten. Keine Strukturvorhersage."""
from messband import fordere,felder
from hashlib import sha256
from math import dist,isfinite
import re
def ausschnitt(quelle,m):
 """Je Kette ein lückenloser, aufsteigend nummerierter Ausschnitt. Die zweite Kette liegt antiparallel."""
 felder(m,'sha256 ketten')
 fordere(type(quelle)==bytes and 80<=len(quelle)<=8000000 and type(m['sha256'])==str and sha256(quelle).hexdigest()==m['sha256'],'Lokale PDB mit geprüfter Prüfsumme wählen.')
 fordere(quelle.count(b'\n')<=100000 and b'\x00' not in quelle,'Nur unkomprimierte PDB.')
 try:text=quelle.decode('ascii')
 except UnicodeDecodeError as err:raise ValueError('Nur unkomprimierte ASCII-PDB.')from err
 a=m['ketten']
 fordere(type(a)==list and len(a)==2,'Zwei DNA-Ketten nötig.')
 grenzen={}
 for t in a:
  felder(t,'kette von bis')
  i=t['kette'];v=t['von'];w=t['bis']
  fordere(type(i)==str and re.fullmatch('[a-zA-Z0-9]',i)and i not in grenzen,'Zwei unterschiedliche Ketten wählen.')
  fordere(type(v)==type(w)==int and 1<=v<w<=9999 and 2<=w-v+1<=32,'Ein Ausschnitt umfasst 2 bis 32 Reste.')
  grenzen[i]=list(range(v,w+1))
 l,r=grenzen
 fordere(len(grenzen[l])==len(grenzen[r]),'Unterschiedlich lange Ausschnitte.')
 reste={(i,j):{} for i,v in grenzen.items()for j in v};basen={};nummern=set()
 for s in text.splitlines():
  fordere(len(s)<=160 and not s.startswith(('MODEL','ENDMDL')),'Eine einzelne Struktur mit festen Spalten wählen.')
  if not s.startswith(('ATOM  ','HETATM')):continue
  fordere(len(s)>=60,'Unvollständige Koordinatenzeile.')
  i=s[21]
  if i not in grenzen:continue
  j=int(s[22:26])
  if j not in grenzen[i]:continue
  code=s[17:20].strip();atom=s[12:16].strip()
  fordere(s.startswith('ATOM  ')and s[16]==s[26]==' ' and code in ('DA','DT','DG','DC') and float(s[54:60])==1.,'Nur eindeutige kanonische DNA-Reste mit vollständiger Besetzung.')
  serie=int(s[6:11])
  fordere(serie>0 and serie not in nummern and re.fullmatch("[A-Z0-9]{1,3}'?",atom) and atom not in reste[i,j]and basen.get((i,j),code[1])==code[1],'Mehrdeutige Atombezeichnung in einem Rest.')
  nummern.add(serie);basen[i,j]=code[1]
  pos=[float(s[h:h+8])for h in (30,38,46)]
  fordere(all(isfinite(d)and abs(d)<10000 for d in pos),'Ungültige Koordinaten.')
  reste[i,j][atom]=pos
 def pruefe(p,q,u,o):
  d=dist(p,q);fordere(u<d<o,'Abstand der erwarteten Partner außerhalb des Prüffensters.')
  return round(d,5)
 ketten=[];ester=[];kontakte=[]
 for i,ns in grenzen.items():
  aus=[]
  for j in ns:
   u=reste[i,j];b=basen.get((i,j))
   fordere(b is not None,'Fehlender Nukleotidrest.')
   grund="C1' C2' C3' C4' O4' C5' O5' O3' N1 C2 N3 C4 C5 C6"
   extra={'A':'N9 C8 N7 N6','G':'N9 C8 N7 O6 N2','T':'O4 O2','C':'N4 O2'}[b]
   fordere(set((grund+' '+extra).split())<=u.keys() and "O2'"not in u,'Unvollständiger Ring oder RNA.')
   for serie in ["O5' C5' C4' C3' O3'","C4' O4' C1' C2' C3'","C1' "+('N9'if b in'AG'else'N1')]:
    st=serie.split()
    for x,y in zip(st,st[1:]):pruefe(u[x],u[y],1.15,1.78)
   if j!=ns[0]:
    fordere('P'in u,'Phosphat fehlt.')
    ester.append([i,j-1,j,pruefe(reste[i,j-1]["O3'"],u['P'],1.35,1.88),pruefe(u['P'],u["O5'"],1.35,1.88)])
   aus.append(dict(kette=i,n=j,base=b,atome=u))
  ketten.append(aus)
 for a,b in zip(ketten[0],ketten[1][::-1],strict=True):
  fordere(a['base']+b['base']in('AT','TA','GC','CG'),'Basen sind nicht komplementär.')
  p,q=(a,b)if a['base']in'AG'else(b,a)
  paare=[('N1','N3'),('N6','O4')]if p['base']=='A'else[('N1','N3'),('O6','N4'),('N2','O2')]
  zeile=[]
  for x,y in paare:
   d=pruefe(p['atome'][x],q['atome'][y],2.45,3.53)
   zeile.append([x,y,d]if p is a else[y,x,d])
  kontakte.append(zeile)
 return dict(sha256=m['sha256'],ketten=ketten,ester=ester,kontakte=kontakte)
