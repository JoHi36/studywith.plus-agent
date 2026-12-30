"""Näherungsmodell für Bindungsorte. Nur bereits belegte HETATM-Datensätze der geladenen PDB."""
from cahuellen import huelle,felder,fordere,_dot,_zahl
import math,re
def ortsliste(quelle,m,belege):
 """Ketten, drei Zeichen lange Restkennung, Nummer und Schweratomzahl müssen gemeinsam stimmen."""
 struktur=huelle(quelle,m)
 for h in struktur["k"]:
  for x,y,z in zip(*[iter(bytes.fromhex(h))]*3):
   fordere(math.hypot(x-128,y-128,z-128)/struktur["h"]+m["radius"]<=.98*m["halb"],"Mindestens ein Punkt verlässt beim Neigen die Kugel.")
 fordere(type(belege)==list and 1<=len(belege)<=8,'Zwischen einem und acht Bindungsorten wählen.')
 nachweis={};plaetze=[]
 for b in belege:
  felder(b,'kette rest nummer atome')
  k,s,n,g=(b[w]for w in ('kette','rest','nummer','atome'))
  fordere(type(k)==str and len(k)==1 and k in m['ketten'] and type(s)==str and re.fullmatch('[A-Z0-9]{3}',s) and type(n)==int and 1<=n<=9999 and type(g)==int and 3<=g<=128,'Kette, Rest oder Anzahl der schweren Atome prüfen.')
  fordere((k,n)not in nachweis,'Doppelte Zuordnung eines Liganden.')
  nachweis[k,n]=s,g,{}
 def xyz(z):
  x=[z[i:i+8]for i in [30,38,46]]
  fordere(all(re.fullmatch(r' *-?[0-9]+[.][0-9]{3}',v)for v in x),'Ungültige Koordinate.')
  return tuple(_zahl(float(v),-9999,9999)for v in x)
 nachbarn={k:[]for k in m['ketten']}
 for z in quelle.decode('ascii').splitlines():
  if z.startswith('ATOM  ')and z[12:16].strip()=='CA'and z[21:22]in nachbarn and z[16:17]in (' ','A'):
   nachbarn[z[21]].append(xyz(z))
  if not z.startswith('HETATM')or z[21:22]not in nachbarn:continue
  fordere(len(z)>=78 and re.fullmatch(r' *-?[0-9]+',z[22:26]),'Unvollständiger HETATM-Eintrag.')
  key=(z[21],int(z[22:26]))
  if key not in nachweis:continue
  s,g,p=nachweis[key]
  fordere(z[17:20]==s and z[26]==' 'and z[16]==' ','Ligand fehlt oder hat mehrere Lagen.')
  name=z[12:16].strip();e=z[76:78].strip()
  if e in ('H','D'):continue
  fordere(e in ('C','O','N','P','S','F','CL','BR','I')and name and name not in p and len(p)<g,'Schweratom fehlt, ist doppelt oder nicht zugelassen.')
  occ=z[54:60]
  fordere(re.fullmatch(r' *[01][.][0-9]{2}',occ)and 0<float(occ)<=1,'Keine gültige Besetzung.')
  a=xyz(z);fordere(a not in p.values(),'Identische Atompositionen im Liganden.');p[name]=a
 X,Y,Z=zip(*m['achse'])
 for (k,n),(s,g,p) in nachweis.items():
  fordere(len(p)==g,'Abweichende Zahl an Schweratomen.')
  # Der geometrische Mittelpunkt ist ein Anker für die Darstellung, keine Messung der Bindung.
  innen=tuple(sum(a)/g for a in zip(*p.values()))
  fordere(any(math.dist(q,r)<=7 for q in p.values()for r in nachbarn[k]),'Kein zugehöriger Cα-Punkt nahe am Liganden.')
  v=[u-b for u,b in zip(innen,m['mitte'])]
  punkt=[round(_dot(v,a)-dz,4)for a,dz in ((X,0),(Y,0),(Z,m['z0']))]
  fordere(math.hypot(*punkt)<=m['halb']*.95 and all(math.dist(punkt,u['ort'])>2 for u in plaetze),'Anker können nicht sicher getrennt dargestellt werden.')
  plaetze.append(dict(kette=k,ort=punkt))
 return struktur,plaetze
