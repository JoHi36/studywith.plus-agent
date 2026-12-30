"""Einfacher wwPDB-Export. Akzeptiert gezielt eine eindeutige ATOM-Tabelle. Kein allgemeiner CIF-Interpreter."""
from messband import fordere,felder
from cahuellen import huelle
import hashlib,re,zlib
_spalten='group_PDB id type_symbol label_atom_id label_alt_id label_comp_id label_asym_id label_entity_id label_seq_id pdbx_PDB_ins_code Cartn_x Cartn_y Cartn_z occupancy B_iso_or_equiv pdbx_formal_charge auth_seq_id auth_comp_id auth_asym_id auth_atom_id pdbx_PDB_model_num'.split()
_aa=set('ALA ARG ASN ASP CYS GLU GLN GLY HIS ILE LEU LYS MET PHE PRO SER THR TRP TYR VAL'.split())
def _lesen(raw):
 fordere(type(raw)==bytes and 48<=len(raw)<=8000000 and raw[:3]==b'\x1f\x8b\x08','Eine gzip-Datei aus der wwPDB angeben.')
 d=zlib.decompressobj(31)
 try:r=d.decompress(raw,16000001)
 except zlib.error as e:raise ValueError('Beschädigter gzip-Datenstrom.')from e
 fordere(d.eof and len(r)<=16000000 and not d.unused_data and not d.unconsumed_tail,'Genau ein vollständiger, begrenzter Datenstrom.')
 fordere(r.count(b'\n')<=160000 and r.isascii() and all(32<=c<127 or c in (10,13,9) for c in r),'Nur ASCII-Tabellen mit begrenzter Zeilenzahl.')
 return r.decode('ascii').splitlines()
def modell(raw,m,kennung):
 """Nur lokale, bytegenau belegte Eingaben. Zahl der Positionen und richtige Pose über m prüfen."""
 felder(m,'sha256 ketten anzahl mitte achse z0 skala halb radius')
 fordere(type(kennung)==str and re.fullmatch('[0-9][A-Z0-9]{3}',kennung),'Vierstellige PDB-Kennung angeben.')
 fordere(type(raw)==bytes and len(raw)<=8000000 and type(m['sha256'])==str and hashlib.sha256(raw).hexdigest()==m['sha256'],'SHA-256 der unveränderten gzip-Quelle abgleichen.')
 s=[x.strip()for x in _lesen(raw)]
 fordere(s and max(map(len,s))<=2048 and s[0]=='data_'+kennung and sum(z.lower().startswith('data_')for z in s)==1,'Kennung oder Datenblock abweichend.')
 fordere([z.split()for z in s if z.lower().startswith('_entry.id')]==[['_entry.id',kennung]],'Abweichende PDB-Kennung.')
 keys=['_atom_site.'+x for x in _spalten]
 ix=[i for i,z in enumerate(s)if z.lower().startswith('_atom_site.')]
 fordere(len(ix)==len(keys)and ix[0]>0 and s[ix[0]-1]=='loop_' and s[ix[0]:ix[0]+len(keys)]==keys,'Eine Schleife mit 21 eindeutigen ATOM-Spalten erforderlich.')
 start=ix[-1]+1
 try:stop=s.index('#',start)
 except ValueError as e:raise ValueError('Ende der Tabelle fehlt.')from e
 fordere(3<=stop-start<=100000 and not any(re.match(r'^(?:ATOM|HETATM)(?:\s|$)',z,re.I) for z in s[:start]+s[stop:]),'Unerwartete Atomdaten.')
 ca=[];reste={};orte=set()
 for nr,z in enumerate(s[start:stop],1):
  a=z.split()
  fordere(len(a)==21 and a[0]=='ATOM' and a[1]==str(nr) and a[2]in ('C','N','O','S','H') and re.fullmatch('[A-Z][A-Z0-9]{0,3}',a[3]) and a[3][0]==a[2],'Atomtyp, Zeilenzahl oder Spalten stimmen nicht.')
  fordere(a[4]=='.' and a[5]in _aa and re.fullmatch('[A-Za-z0-9]',a[6]) and re.fullmatch('[1-9][0-9]{0,3}',a[7]) and re.fullmatch('[1-9][0-9]{0,3}',a[8]) and a[9]=='?','Mehrdeutige Kette, Sequenz oder Lage.')
  fordere(all(re.fullmatch(r'-?[0-9]{1,4}\.[0-9]{3}',v) and len(v)<=8 for v in a[10:13]) and a[13]=='1.00' and re.fullmatch(r'[0-9]{1,4}\.[0-9]{2}',a[14]) and a[15]in ('?','-1','1'),'Koordinaten oder Belegung prüfen.')
  fordere(a[16:]==[a[8],a[5],a[6],a[3],'1'],'Nur ein Modell mit gleichen Autoren- und Archivkennungen.')
  k=a[6],a[8]
  fordere(reste.setdefault(k,(a[5],a[7]))==(a[5],a[7]) and (k,a[3])not in orte,'Doppelte oder abweichende Atomstelle.')
  orte.add((k,a[3]))
  if a[3]=='CA':
   fordere(len(ca)<5200,'Zu viele Stützpunkte.')
   ca.append(f'ATOM  {nr:5}  CA  {a[5]} {a[6]}{a[8]:>4}    {a[10]:>8}{a[11]:>8}{a[12]:>8}  1.00  0.00           C  \n')
 fordere(len(ca)==len(reste) and set(k[0]for k in reste)==set(m['ketten']) if type(m['ketten'])==str else False,'Genau ein Cα je belegtem Rest und alle Ketten abbilden.')
 intern=''.join(ca).encode('ascii')
 return huelle(intern,dict(m,sha256=hashlib.sha256(intern).hexdigest()))
