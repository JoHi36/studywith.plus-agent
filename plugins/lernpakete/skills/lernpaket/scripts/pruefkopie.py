"""Eine lokale Prüffassung einfrieren, während neue Szenen parallel entstehen.
Liest ausschließlich die eigenen, vertrauten Quellen im ausgelieferten Skriptordner.
"""
import argparse,hashlib,json,os
from pathlib import Path
from teilbeleg import werkzeuge

def sammlung(quelle):
 erg={};gesamt=0
 for wurzel,ordner,dateien in os.walk(quelle,followlinks=False):
  o=Path(wurzel)
  for n in list(ordner):
   if (o/n).is_symlink():raise ValueError('Keine verknüpften Ordner im Prüfwerkzeug.')
   if n=='__pycache__':ordner.remove(n)
  for name in dateien:
   p=o/name
   if p.is_symlink()or not p.is_file():raise ValueError('Nur normale lokale Dateien verwenden.')
   if p.suffix not in {'.py','.js','.mjs','.html','.css'}:raise ValueError('Unerwartete Datei im Skriptordner.')
   gesamt+=p.stat().st_size
   if gesamt>16*1024*1024 or len(erg)>=1024:raise ValueError('Ungewöhnlicher Umfang der Prüfdateien.')
   b=p.read_bytes()
   if not b:raise ValueError('Leere Prüfdatei.')
   erg[p.relative_to(quelle)]=b
 return erg

def kopie(ziel):
 quelle=Path(__file__).resolve().parent
 if ziel.is_symlink()or ziel.exists()or not ziel.parent.is_dir():raise ValueError('Neuen Ordner direkt in einer eigenen Arbeitsablage wählen.')
 ziel=ziel.resolve()
 if ziel==quelle or quelle in ziel.parents:raise ValueError('Das Ziel muss außerhalb der Quelle liegen.')
 vor=werkzeuge();daten=sammlung(quelle)
 if Path('testlauf.py')not in daten or Path('teilbeleg.py')not in daten:raise ValueError('Prüffassung unvollständig.')
 # Niemals einen bestehenden Prüfordner verändern. Auch ein zweiter gleichzeitiger Lauf darf nichts ersetzen.
 ziel.mkdir(mode=0o700,parents=False,exist_ok=False)
 for rel,b in daten.items():
  p=ziel/rel;p.parent.mkdir(parents=True,exist_ok=True)
  with p.open('xb') as f:f.write(b)
 if sammlung(ziel)!=daten or sammlung(quelle)!=daten or werkzeuge()!=vor:
  raise ValueError('Abweichender Stand. Unvollständige Kopie nicht verwenden.')
 return {'werkzeuge':vor,'dateien':{str(k):hashlib.sha256(v).hexdigest()for k,v in sorted(daten.items())}}

if __name__=='__main__':
 arg=argparse.ArgumentParser(description=__doc__)
 arg.add_argument('ziel',type=Path)
 print(json.dumps(kopie(arg.parse_args().ziel),sort_keys=True,ensure_ascii=False,indent=2))
