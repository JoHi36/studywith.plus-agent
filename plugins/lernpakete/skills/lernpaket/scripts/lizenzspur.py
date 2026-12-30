"""Prüft lokal die dokumentierte Lizenzkette konkreter Medien. Kein Abruf und keine Rechtsauskunft."""
from pathlib import Path
from urllib.parse import urlsplit
import argparse,base64,hashlib,json,re

def quelle(url):
 if type(url)!=str or len(url)>1024 or any(ord(x)<33 for x in url):return False
 try:
  p=urlsplit(url)
  return p.scheme=='https' and bool(p.hostname) and p.username is None and p.password is None and not p.query
 except ValueError:return False

def kennung(text):
 if type(text)!=str:return ''
 t=re.sub('[-_ ]+','-',text.upper().strip())
 if t in ('CC0-1.0','CC-BY-SA-2.0-DE','PD-AUTHOR','PD-SELF'):return t
 return t if re.fullmatch(r'CC-BY(?:-NC)?(?:-SA|-ND)?-(?:1\.0|2\.0|2\.5|3\.0|4\.0)',t) else ''

def freigabe(name):
 """Verlangt den konkreten Wortlaut von Commons PD-author einschließlich weltweiter Freigabe und Rückfallklausel."""
 return ('This work has been released into the public domain by its author, '+name+'. This applies worldwide. In some countries this may not be legally possible; if so: '+name+' grants anyone the right to use this work for any purpose, without any conditions, unless such conditions are required by law.')

def selbstfreigabe():
 """Die Erklärung stammt vom hochladenden Rechteinhaber. Urheber und Eigenwerk zusätzlich am selben Beleg prüfen."""
 return ('I, the copyright holder of this work, release this work into the public domain. This applies worldwide. In some countries this may not be legally possible; if so: I grant anyone the right to use this work for any purpose, without any conditions, unless such conditions are required by law.')
def pruefe(akte,material=None):
 felder={'sha256','urheber','fundort','lizenz','original','ursprungslizenz'}
 lizenzen={kennung(akte.get(k))for k in ('lizenz','ursprungslizenz')}if type(akte)==dict else set()
 if lizenzen & {'PD-AUTHOR','PD-SELF'}:felder|={'erklaerung','belegSha256'}
 if 'PD-SELF' in lizenzen:felder|={'eigenwerk','belegUrheber'}
 if type(akte)!=dict or set(akte)!=felder:raise ValueError('Erwartet werden nur '+', '.join(sorted(felder)))
 if not all(type(v)==str and v.strip() and len(v)<=1024 for v in akte.values()):raise ValueError('Fehlender oder fehlerhafter Nachweis')
 if not re.fullmatch('[a-f0-9]{64}',akte['sha256']):raise ValueError('Ungültiger SHA-256-Wert')
 if not all(quelle(akte[s]) for s in ('fundort','original')):raise ValueError('Öffentliche, dauerhafte HTTPS-Nachweise ohne Anmelde- oder Abfrageparameter verwenden')
 merker=[]
 found,source=(kennung(akte[k])for k in ('lizenz','ursprungslizenz'))
 if lizenzen & {'PD-AUTHOR','PD-SELF'}:
  if not re.fullmatch('[a-f0-9]{64}',akte['belegSha256']):raise ValueError('Hash der archivierten Fundseite fehlt.')
  u=urlsplit(akte['fundort'])
  if u.netloc!='commons.wikimedia.org' or not u.path.startswith('/wiki/File:') or urlsplit(akte['original']).netloc!='upload.wikimedia.org':merker.append('Freigabe auf Commons mit zugehöriger Datei prüfen.')
  if 'PD-SELF' in lizenzen:
   if akte['eigenwerk']!='Own work' or akte['belegUrheber']!=akte['urheber']:merker.append('Urheber und Eigenwerk aus derselben Commons-Dateiseite abgleichen.')
   if akte['erklaerung']!=selbstfreigabe():merker.append('Weltweite Eigenfreigabe mit Rückfallklausel prüfen.')
  elif akte['erklaerung']!=freigabe(akte['urheber']):merker.append('Weltweite Freigabe durch diesen Urheber und Rückfallklausel am Original prüfen.')
 if not (source and found):merker.append('Unbekannte Rechteangabe. Einzelfall prüfen.')
 if source and found and source!=found:merker.append('Lizenzangaben weichen ab. Zusätzliche Erlaubnis oder zutreffende Mehrfachlizenz klären.')
 if any('-NC-'in k for k in (source,found)):merker.append('NC erlaubt kommerzielle Nutzung nicht pauschal.')
 if any('-ND-'in k for k in (source,found)):merker.append('ND schränkt die Weitergabe von Bearbeitungen ein.')
 if material is not None:
  digest=hashlib.sha256(material).hexdigest()
  if digest!=akte['sha256']:merker.append('Datei passt nicht zum Mediennachweis.')
 return dict(sha256=akte['sha256'],fundort=found,original=source,klaeren=merker,shareAlike=any('-SA-'in k for k in (found,source)))

def paketspur(datei,akten):
 """Akten über fest zugewiesene Medienkennungen an die tatsächlichen Bytes im Paket binden."""
 if type(akten)!=dict or not akten:raise ValueError('Medienkennungen fehlen')
 medien={s['id']:s for s in datei['assets']}
 if len(medien)!=len(datei['assets']) or not set(akten)<=set(medien):raise ValueError('Medienkennung fehlt oder doppelt')
 liste={}
 for key,a in akten.items():
  m=medien[key];inhalt=base64.b64decode(m['data'],validate=True)
  r=pruefe(a,inhalt)
  for z in ('urheber','fundort','lizenz'):
   if a[z] not in m.get('credit',''):r['klaeren'].append(z+' im Mediennachweis der Aufgabe prüfen.')
  liste[key]=r
 return liste

if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__)
 p.add_argument('paket',type=Path);p.add_argument('akten',type=Path)
 a=p.parse_args()
 r=paketspur(json.loads(a.paket.read_bytes()),json.loads(a.akten.read_bytes()))
 print(json.dumps(r,ensure_ascii=False,indent=2))
 raise SystemExit(1 if any(t['klaeren']for t in r.values())else 0)
