"""Abgeschlossene Bedienreihen nach einer Unterbrechung sicher zuordnen.

Nur eigene, vertrauenswürdige Prüfpfade verwenden. Diese Kontrollen erkennen
Verwechslungen und abgebrochene Reihen. Sie authentifizieren keinen fremden Bericht.
"""
from pathlib import Path
import hashlib, json, os, platform, shutil, subprocess
from importlib.metadata import version

def _ok(wert,grund):
 if not wert:raise ValueError(grund)

def sha(b):return hashlib.sha256(b).hexdigest()

def werkzeuge():
 basis=Path(__file__).resolve().parent
 daten={}
 for p in sorted(basis.rglob('*')):
  if p.suffix not in ('.js','.mjs','.py','.html','.css') or not p.is_file():continue
  _ok(not p.is_symlink(),'Verknüpfte Prüfquelle.')
  daten[p.relative_to(basis).as_posix()]=sha(p.read_bytes())
 browser=shutil.which('chromium')
 _ok(browser,'Kein Chromium für die Prüfung.')
 daten.update(python=platform.python_version(),playwright=version('playwright'),
              browser=subprocess.check_output([browser,'--version'],timeout=10).decode().strip())
 return sha(json.dumps(daten,sort_keys=True).encode())

def reihen(paket,breite,thema,art):
 _ok(type(breite)==int and breite in (320,390,1280) and thema in ('dark','light') and art in ('fest','apparat','rechnen'),'Unzulässige Reihe.')
 basis=str(breite)+'-'+thema
 felder={}
 for f in paket['fragments']:
  gruppe='rechnen' if f.get('formula') else 'apparat' if f['shell']=='app' else 'fest'
  if gruppe!=art:continue
  stufen=[f]*3 if gruppe=='rechnen' else [f,*f.get('stufen',[])]
  for i,t in enumerate(stufen,1):
   if art=='apparat':
    n=len(t['inputs'])
    _ok(n>0,'Modell ohne Eingaben.')
    arten=['gut','erstes']+['feld'+str(j) for j in range(1,n-1)]+(['letztes'] if n>1 else [])
   else:arten=['gut','falsch']
   for typ in arten:
    name=basis+('-'+typ if art=='apparat' else '')
    schluessel=(f['id'],i,typ)
    z=felder.setdefault(name,set())
    _ok(schluessel not in z,'Doppelte Aufgabe.')
    z.add(schluessel)
 _ok(felder,'Leere Reihe.')
 return felder

def _datei(p,maximum):
 _ok(not p.is_symlink() and p.is_file() and 0<p.stat().st_size<=maximum,'Bericht fehlt oder hat unzulässige Größe.')
 return p.read_bytes()

def _pfad(root,art,zweig):
 # Sämtliche Teilpfade stammen aus der lokalen Auswahl und reihen(), nie aus einem Bericht.
 p=root/art/zweig
 _ok(root.is_dir() and not root.is_symlink() and not (root/art).is_symlink() and not p.is_symlink(),'Verknüpfung im Prüfpfad.')
 return p

def _gruppe(root,kontext,paket,breite,thema,art):
 daten={}
 for name,soll in reihen(paket,breite,thema,art).items():
  raw=_datei(_pfad(root,art,name)/'bericht.json',64*1024*1024)
  d=json.loads(raw)
  _ok(d['sha256']==kontext['paket'] and not d.get('seitenfehler'),'Andere Fassung oder Seitenfehler.')
  if art=='apparat':
   _ok(d['schema']==thema and d['abmessungen']==[breite,{320:620,390:784,1280:900}[breite]]
       and name==str(breite)+'-'+thema+'-'+d['modus'],'Falsche Ansicht oder Bedienart.')
  else:
   _ok(d['thema']==thema and d['breite']==breite and d['seitenfehler']==[] and 'modus' not in d,'Falsche Ansicht.')
   if art=='rechnen':_ok(kontext['rechnung'] and d['vergleich']==kontext['rechnung'],'Vergleichsrechnung abweichend.')
  ist=set()
  for zeile in d['versuche']:
   _ok(zeile.get('ok') is True and type(zeile['stufe'])==int,'Fehlerhafter Versuch.')
   if art!='apparat':_ok(type(zeile['richtig'])==bool,'Versuchsart fehlt.')
   typ=d['modus'] if art=='apparat' else ('gut' if zeile['richtig'] else 'falsch')
   eintrag=(zeile['id'],zeile['stufe'],typ)
   _ok(eintrag not in ist,'Doppelter Versuch.')
   ist.add(eintrag)
  _ok(ist==soll,'Unvollständige oder unerwartete Bedienreihe.')
  daten[name]=raw
 return daten

def _vermerk(kontext,daten):
 return json.dumps(dict(kontext=kontext,berichte={k:sha(b)for k,b in daten.items()}),sort_keys=True).encode()

def schliessen(root,kontext,paket,breite,thema,art):
 daten=_gruppe(root,kontext,paket,breite,thema,art)
 p=_pfad(root,art,sorted(daten)[0])/'Teilbeleg.json'
 tmp=p.with_suffix('.neu')
 _ok(not p.exists() and not p.is_symlink(),'Teilbeleg existiert bereits.')
 with tmp.open('xb') as f:
  f.write(_vermerk(kontext,daten));f.flush();os.fsync(f.fileno())
 os.replace(tmp,p)

def uebernehmen(alt,neu,kontext,paket,breite,thema,art):
 if alt is None:return False
 reihe=sorted(reihen(paket,breite,thema,art))[0]
 p=_pfad(alt,art,reihe)/'Teilbeleg.json'
 _ok(not p.is_symlink(),'Verknüpfter Teilbeleg.')
 if not p.exists():return False
 beleg=_datei(p,131072)
 daten=_gruppe(alt,kontext,paket,breite,thema,art)
 _ok(beleg==_vermerk(kontext,daten),'Andere Datei, Player- oder Werkzeugversion. Neue Prüfung ohne --fortsetzen starten.')
 for name,raw in daten.items():
  ordner=_pfad(neu,art,name)
  ordner.mkdir(parents=True,exist_ok=False)
  with (ordner/'bericht.json').open('xb')as f:f.write(raw)
 schliessen(neu,kontext,paket,breite,thema,art)
 return True
