"""Aus genau einer belegten PDB-Struktur kompakte Cα-Koordinaten für drehbare Proteinuntereinheiten gewinnen."""
from messband import felder,fordere
from pathlib import Path
import math,hashlib,re
def _zahl(x,lo,hi):
 fordere(type(x)in(float,int) and lo<=x<=hi and math.isfinite(x),'Koordinate oder Skala außerhalb des darstellbaren Bereichs.')
 return x
def _vektor(x,wert):
 fordere(type(x)==list and len(x)==3,'Drei Komponenten angeben.')
 return [_zahl(q,-wert,wert)for q in x]
def _dot(x,y):return sum(u*v for u,v in zip(x,y))
def huelle(quelle,m):
 """quelle enthält die unveränderten Dateibytes. Achsen stehen in den Spalten. Drehachse ist +z zum Betrachtenden."""
 felder(m,'sha256 ketten anzahl mitte achse z0 skala halb radius')
 fordere(type(quelle)==bytes and 80<=len(quelle)<=8000000 and type(m['sha256'])==str and hashlib.sha256(quelle).hexdigest()==m['sha256'],'PDB mit gesichertem SHA-256 verwenden.')
 fordere(quelle.count(b'\n')<=100000 and b'\x00' not in quelle,'Eigenschaften der PDB prüfen.')
 namen=m['ketten'];n=m['anzahl']
 fordere(type(namen)==str and bool(re.fullmatch('[A-Za-z0-9]{1,16}',namen)) and len(namen)==len(set(namen)),'Unterscheidbare einstellige Kettenkennungen angeben.')
 fordere(type(n)==list and len(namen)==len(n) and all(type(i)==int and 3<=i<=(4800 if len(n)==1 else 2400) for i in n) and sum(n)<=5200,'3 bis 2400 Stützpunkte je Kette, zusammen höchstens 5200. Für eine Einzelkette sind bis zu 4800 zulässig.')
 C=_vektor(m['mitte'],9999);A=m['achse']
 fordere(type(A)==list and len(A)==3,'Drei Achsen angeben.')
 X,Y,Z=zip(*[_vektor(x,1) for x in A])
 for i,p in enumerate((X,Y,Z)):
  for j,q in enumerate((X,Y,Z)):fordere(abs(_dot(p,q)-int(i==j))<1e-6,'Die Achsen müssen orthonormal sein.')
 fordere(_dot([X[(i+1)%3]*Y[(i+2)%3]-Y[(i+1)%3]*X[(i+2)%3]for i in range(3)],Z)>.999999,'Gespiegeltes Koordinatensystem.')
 sk=_zahl(m['skala'],.5,16);z0=_zahl(m['z0'],-2000,2000)
 halb=_zahl(m['halb'],8,245);r=_zahl(m['radius'],1,6)
 fordere(.007<=r/halb<=.19 and r*sk>=2,'Stützradius und Vergrößerung passen nicht zur Abtastung.')
 a={k:bytearray()for k in namen};ident=set();punkte=set()
 try:s=quelle.decode('ascii')
 except UnicodeDecodeError as err:raise ValueError('Nur unkomprimierte ASCII-PDB.')from err
 for z in s.splitlines():
  fordere(len(z)<=160 and not z.startswith(('MODEL ','ENDMDL')),'Eine Struktur mit festen Spalten verwenden.')
  if not z.startswith('ATOM  ')or z[12:16].strip()!='CA' or z[16:17]not in (' ','A')or z[21:22]not in a:continue
  k=z[21]
  fordere(len(z)>=78 and z[76:78].strip()=='C' and re.fullmatch('[A-Z]{3}',z[17:20])and re.fullmatch('[ ]*-?[0-9]+[ A-Z]',z[22:27]),'Ungültige Cα-Zeile.')
  key=(k,int(z[22:26]),z[26]);fordere(key not in ident,'Doppelter Cα-Ort.');ident.add(key)
  f=[z[j:j+8]for j in (30,38,46)]
  fordere(all(re.fullmatch(r' *-?[0-9]+[.][0-9]{3}',v)for v in f),'Ungültige Koordinatenfelder.')
  v=[float(y)-x for x,y in zip(C,f)]
  xyz=tuple(round((_dot(v,p)-q)*sk)for p,q in ((X,0),(Y,0),(Z,z0)))
  fordere(all(-128<=u<=127 for u in xyz) and xyz not in punkte,'Stützpunkte nicht eindeutig abbildbar.')
  fordere(math.hypot(*xyz[:2])/sk+r<=.98*halb,'Drehkreis verlässt die Zeichenfläche.')
  punkte.add(xyz);a[k].extend(b+128 for b in xyz)
  fordere(len(a[k])<=3*n[namen.index(k)],'Mehr Punkte als belegt.')
 fordere([len(v)//3 for v in a.values()]==n,'Abweichende Zahl von Cα-Punkten.')
 return dict(k=[v.hex()for v in a.values()],h=sk)
def szene():
 return Path(__file__).with_name('szene').joinpath('caober.js').read_text(encoding='utf-8')
