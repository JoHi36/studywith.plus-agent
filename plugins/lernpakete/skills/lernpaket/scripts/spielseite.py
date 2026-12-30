"""Prüft die vom Spieler nach JSON.stringify eingebettete Aufgabe und die ganze Spielerseite."""
from pathlib import Path
from decimal import Decimal
import subprocess,json,hashlib,shutil
def _obj(pairs):
    if len(set(k for k,v in pairs))!=len(pairs):raise ValueError('Doppelter Schlüssel')
    return dict(pairs)
def _invalid(x):raise ValueError('Keine endliche Zahl')
def _wert(b):
    return json.loads(b.decode('utf-8'),parse_float=Decimal,parse_int=Decimal,parse_constant=_invalid,object_pairs_hook=_obj)
def _gleich(a,b):
    if type(a)!=type(b):return False
    if isinstance(a,dict):return list(a)==list(b) and all(_gleich(a[k],b[k])for k in a)
    if isinstance(a,list):return len(a)==len(b) and all(_gleich(l,r)for l,r in zip(a,b))
    return a==b
def spielfassung(rohdaten):
    # Reine Datenkonversion wie pruefen.mjs, ohne Auswertung von Paketcode.
    if not isinstance(rohdaten,bytes) or not rohdaten:raise ValueError('Paketbytes erwartet')
    wert=_wert(rohdaten)
    if not isinstance(wert,dict):raise ValueError('Paketobjekt erwartet')
    code="const fs=require('node:fs');const p=JSON.parse(fs.readFileSync(0,'utf8'));process.stdout.write(JSON.stringify(p))"
    norm=subprocess.run([shutil.which('node') or '/usr/bin/node','--no-addons','--disallow-code-generation-from-strings','-e',code],input=rohdaten,stdout=subprocess.PIPE,stderr=subprocess.PIPE,env={},timeout=45,check=True).stdout
    if not _gleich(wert,_wert(norm)):raise ValueError('Verlust bei der Zahlen- oder Datenkonversion')
    return norm.replace(b'<',br'\u003c')
def spielseite(daten,vorlage,seite):
    paket=Path(daten).read_bytes()
    text=Path(vorlage).read_bytes()
    probe=Path(seite).read_bytes()
    mark=b'id="paket">null</script>'
    if text.count(mark)!=1:raise ValueError('Ein einzelner Platzhalter ist nötig')
    konvertiert=spielfassung(paket)
    if probe!=text.replace(mark,b'id="paket">'+konvertiert+b'</script>'):raise ValueError('Spielseite weicht ab')
    sha=lambda x:hashlib.sha256(x).hexdigest()
    return dict(paket=sha(paket),vorlage=sha(text),spielseite=sha(probe),eingebettet=sha(konvertiert),bytes=len(konvertiert),formatiert=paket.replace(b'<',br'\u003c')!=konvertiert)
if __name__=='__main__':
    import sys
    if len(sys.argv)!=4:raise SystemExit('spielseite.py Paket.plus Vorlage.html Probe.html')
    print(json.dumps(spielseite(*sys.argv[1:]),ensure_ascii=False,indent=2))
