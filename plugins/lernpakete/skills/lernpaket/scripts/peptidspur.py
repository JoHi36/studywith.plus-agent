"""Auszug des Rückgrats für einen O–N-Abstandsvergleich. Keine automatische Zuteilung von H-Brücken."""
from messband import felder,fordere
from pathlib import Path
import math,hashlib,re
def _d(a,b):return [x-y for x,y in zip(a,b,strict=True)]
def _dot(a,b):return sum(x*y for x,y in zip(a,b,strict=True))
def _v(a,b):return [a[(i+1)%3]*b[(i+2)%3]-a[(i+2)%3]*b[(i+1)%3]for i in range(3)]
def _n(v):
 h=math.hypot(*v);fordere(h>.00001,'Richtung nicht bestimmt')
 return [x/h for x in v]
def _mittel(v):return [sum(a)/len(v)for a in zip(*v,strict=True)]
def _i(v):return type(v)==int and 1<=v<=9999
def auszug(quelle,m):
 felder(m,'sha256 kette abschnitte art akzeptor kandidaten ziel')
 fordere(type(quelle)==bytes and 80<=len(quelle)<=8000000 and type(m['sha256'])==str and hashlib.sha256(quelle).hexdigest()==m['sha256'],'PDB mit gesichertem SHA-256 verwenden.')
 fordere(quelle.count(b'\n')<=100000 and b'\x00' not in quelle,'Eigenschaften der PDB prüfen.')
 try:zeilen=quelle.decode('ascii').splitlines()
 except UnicodeDecodeError as err:raise ValueError('Nur unkomprimierte ASCII-PDB.')from err
 k=m['kette'];a=m['abschnitte'];art=m['art'];i=m['akzeptor'];jj=m['kandidaten'];j=m['ziel']
 fordere(type(k)==str and re.fullmatch('[a-zA-Z0-9]',k)and type(art)==str and art in ('alpha','parallel','antiparallel'),'Kette und Sekundärstruktur prüfen.')
 fordere(type(a)==list and len(a)==(1 if art=='alpha'else 2) and all(type(z)==list and len(z)==2 and all(_i(u)for u in z)and 4<=z[1]-z[0]<=23 for z in a),'Ein oder zwei Ausschnitte mit je 5 bis 24 Resten auswählen.')
 bereiche=[list(range(u,v+1))for u,v in a];nummern=set(sum(bereiche,[]))
 fordere(len(nummern)==sum(map(len,bereiche)),'Keine doppelte Sequenz.')
 fordere(_i(i) and i in bereiche[0] and type(jj)==list and len(jj)==3 and all(_i(u) and u in bereiche[-1][1:] and abs(u-i)>1 for u in jj)and len(set(jj))==3 and _i(j)and j in jj,'CO und drei unterschiedliche NH-Partner innerhalb des Ausschnitts wählen.')
 fordere(art!='alpha' or j==i+4,'Die α-Helix wird am Kontakt i zu i+4 gezeigt.')
 at={};namen={};helix=[];blatt=[]
 for t in zeilen:
  fordere(len(t)<=160 and not t.startswith(('MODEL ','ENDMDL')),'Eine Struktur mit festen Spalten verwenden.')
  if t.startswith('HELIX ')and t[19:20]==k and t[31:32]==k and t[25:26]==t[37:38]==' ' and t[38:40].strip()=='1':helix.append([int(t[21:25]),int(t[33:37])])
  if t.startswith('SHEET ')and t[21:22]==k and t[32:33]==k and t[26:27]==t[37:38]==' ':blatt.append(([int(t[22:26]),int(t[33:37])],t[11:14],int(t[7:10]),int(t[38:40])))
  if not t.startswith('ATOM  ')or t[21:22]!=k:continue
  nom=t[12:16].strip()
  if nom not in ('N','CA','C','O'):continue
  num=int(t[22:26])
  if num not in nummern:continue
  fordere(len(t)>=78 and t[16]==t[26]==' ' and t[76:78].strip()==nom[0] and t[17:20]in 'ALA ARG ASN ASP CYS GLU GLN GLY HIS ILE LEU LYS MET PHE PRO SER THR TRP TYR VAL'.split() and t[17:20]==namen.setdefault(num,t[17:20]),'Mehrdeutige Kette, Seitenkette oder Insertion.')
  fordere((num,nom)not in at,'Atom mehrfach vorhanden.')
  pos=[t[h:h+8]for h in (30,38,46)]
  fordere(all(re.fullmatch(r' *-?[0-9]+[.][0-9]{3}',v)for v in pos)and bool(re.fullmatch(r' *1[.]00',t[54:60])),'Koordinaten und Besetzungszahl prüfen.')
  at[num,nom]=tuple(map(float,pos))
 fordere(len(at)==4*len(nummern) and len(at)==len(set(at.values())),'Rückgrat unvollständig oder mehrdeutig.')
 if art=='alpha':fordere(sum(p<=a[0][0] and q>=a[0][1] for p,q in helix)==1,'α-Helix in der Strukturdatei prüfen.')
 else:
  gruppen=[[f for f in blatt if f[0][0]<=p and f[0][1]>=q]for p,q in a]
  fordere(all(len(g)==1 for g in gruppen),'β-Stränge in der Datei prüfen.')
  u,v=sorted([g[0]for g in gruppen],key=lambda t:t[2])
  fordere(u[1].strip()and u[1]==v[1] and u[2]+1==v[2] and v[3]==(1 if art=='parallel'else -1),'Richtung und Nachbarschaft der Stränge prüfen.')
 for nr in bereiche:
  for t in nr:
   fordere(1.30<math.dist(at[t,'CA'],at[t,'N'])<1.6 and 1.36<math.dist(at[t,'CA'],at[t,'C'])<1.69 and 1.06<math.dist(at[t,'C'],at[t,'O'])<1.4,'Bindungslängen im Rückgrat prüfen.')
   if t>nr[0]:fordere(1.15<math.dist(at[t,'N'],at[t-1,'C'])<1.51 and 3.5<math.dist(at[t,'CA'],at[t-1,'CA'])<4.2,'Ausschnitt ohne Lücke und mit trans-Peptidbindungen auswählen.')
 for t in jj:fordere(namen[t]!='PRO','Peptidisch gebundenes Prolin kann keine NH-Gruppe beitragen.')
 messung=[math.dist(at[i,'O'],at[z,'N'])for z in jj]
 fordere(2.5<=messung[jj.index(j)]<=3.25 and all(z==j or v>3.32 for z,v in zip(jj,messung)),'Kein eindeutiges kurzes O–N-Paar.')
 h=_n(_d([0.,0.,0.],_mittel([_n(_d(at[j,'CA'],at[j,'N'])),_n(_d(at[j-1,'C'],at[j,'N']))])))
 fordere(_dot(h,_n(_d(at[i,'O'],at[j,'N'])))>.80,'Richtung der NH-Gruppe und O-Lage passen nicht zusammen.')
 linien=[[at[t,'CA']for t in s]for s in bereiche]
 mitte=_mittel(sum(linien,[]));linie=linien[0]
 if art=='alpha':
  X=_n(_d(_mittel(linie[-4:]),_mittel(linie[:4])))
  auf=_d(at[i,'O'],mitte)
 else:
  X=_n(_d(_mittel(linie[-2:]),_mittel(linie[:2])))
  auf=_d(_mittel(linie),_mittel(linien[-1]))
  fordere((1 if art=='parallel' else -1)*_dot(X,_n(_d(linien[1][-1],linien[1][0])))>.5,'Abweichender Verlauf der β-Stränge.')
 Z=_n(_v(X,auf));Y=_n(_v(Z,X))
 def lage(t,atom):
  p=_d(at[t,atom],mitte);return [round(_dot(p,r),4)for r in (X,Y,Z)]
 feld=[[[lage(n,h)for h in ('CA','C','O','N')]for n in nr]for nr in bereiche]
 return dict(feld=feld,start=[nr[0]for nr in bereiche],art=art,co=i,nh=jj[:],abstand=[round(r,4)for r in messung])
def szene():return Path(__file__).with_name('szene').joinpath('peptidspur.js').read_text(encoding='utf-8')
