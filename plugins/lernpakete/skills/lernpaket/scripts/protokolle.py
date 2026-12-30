"""Reportdateien eines abgeschlossenen Testlaufs platzsparend sichern. Screenshots separat aufbewahren."""
from pathlib import Path
import json,hashlib,argparse,re
from abnahme import review
from pruefen import require
namen={'Teilbeleg.json','Fortsetzung.json','bericht.json','zusammen.json','Desktop.json','Farbprobe.json','Vorab.json','Ansichten.json'}
def h(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def dateien(root):
 require(root.is_dir() and not root.is_symlink(),'Nur lokaler Prüfpfad ohne Verknüpfungen.')
 erg={}
 for p in root.rglob('*'):
  require(not p.is_symlink(),'Verknüpfungen im Prüfpfad nicht zulässig.')
  if p.name in namen:
   require(p.is_file(),'Protokolldatei erwartet.')
   erg[p.relative_to(root).as_posix()]=h(p)
 return erg
def abgleich(src,root,vorlage):
 require(re.fullmatch('[a-f0-9]{64}',vorlage) is not None,'Fingerabdruck der Vorlage fehlt.')
 daten=dateien(root)
 require('zusammen.json' in daten,'Abschluss fehlt.')
 res=review(src,[root])
 require(res==json.loads((root/'zusammen.json').read_bytes()) and res['vollstaendigFuerExpliziteStufen'] and not res['separatPruefen'] and not res['fehler'] and res['erfolgreich']==res['protokollierteVersuche']==res['erwarteteVersuche'],'Lücken oder doppelte Versuche.')
 for name in daten:
  if name.endswith('Ansichten.json'):
   b=json.loads((root/name).read_bytes())
   require(b.get('vorlage')==vorlage and b.get('sha256')==res['sha256'],'Abweichender Player oder Paketstand in der Sichtung.')
 return dict(sha256=res['sha256'],vorlage=vorlage,belege=daten,versuche=res['erfolgreich'])
def nachweis(src,root,vorlage):
 ergebnis=abgleich(src,root,vorlage)
 with (root/'Lauf.json').open('x',encoding='utf-8') as f:json.dump(ergebnis,f,ensure_ascii=False,indent=2,sort_keys=True)
 return ergebnis
def lesen(src,root):
 p=root/'Lauf.json'
 require(p.is_file() and not p.is_symlink(),'Prüfnachweis fehlt.')
 d=json.loads(p.read_bytes())
 require(d==abgleich(src,root,d['vorlage']),'Die gespeicherten Prüfberichte sind nicht mehr identisch.')
 return d
def sichern(src,root,ordner):
 d=lesen(src,root)
 require(not ordner.resolve().is_relative_to(root.resolve()),'Ziel separat vom Prüfpfad wählen.')
 ordner.mkdir(parents=True,exist_ok=False,mode=0o700)
 for name in [*d['belege'],'Lauf.json']:
  ziel=ordner/name;ziel.parent.mkdir(parents=True,exist_ok=True)
  with ziel.open('xb') as f:f.write((root/name).read_bytes())
 require(lesen(src,ordner)==d,'Sicherung weicht ab.')
 return d
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__)
 for k in ('paket','lauf','ziel'):p.add_argument(k,type=Path)
 a=p.parse_args()
 print(json.dumps(sichern(a.paket,a.lauf,a.ziel),ensure_ascii=False,indent=2))
