"""Löst eine ausdrücklich benannte Abbildung anhand der Aufgabe und ihres Dateiinhalts auf.
Liest ausschließlich die bereits vorhandenen eingebetteten Daten. Ändert keine Aufgabe.
"""
import base64,binascii,hashlib,re
def bindungen(paket,bilder):
 """bilder ist eine Zuordnung von Aufgabenkennungen zu unabhängig geprüften SHA-256-Werten."""
 if type(paket)!=dict or type(bilder)!=dict or not 1<=len(bilder)<=200:raise ValueError('1 bis 200 einzelne Aufgaben angeben.')
 if not all(type(k)==type(wert)==str and k.strip()==k and k and re.fullmatch('[a-f0-9]{64}',wert)for k,wert in bilder.items()):
  raise ValueError('Eine Aufgabenkennung und den SHA-256-Wert der Bilddatei angeben.')
 def tabelle(name):
  arr=paket.get(name)
  if type(arr)!=list or not all(type(x)==dict and type(x.get('id'))==str and x['id'].strip() for x in arr):raise ValueError('Fehlende Kennung in '+name)
  idx={x['id']:x for x in arr}
  if len(idx)!=len(arr):raise ValueError('Kennungen doppelt in '+name)
  return idx
 aufgaben=tabelle('fragments');medien=tabelle('assets')
 werte={};aus={}
 for aufgabe,soll in bilder.items():
  bild=aufgaben.get(aufgabe,{}).get('image')
  if type(bild)!=dict or bild.get('at')!='task' or type(bild.get('asset'))!=str or bild['asset'] not in medien:raise ValueError('Kein eindeutiges Ausgangsbild an der Aufgabe.')
  nr=bild['asset']
  if nr not in werte:
   roh=medien[nr].get('data')
   if type(roh)!=str or not 0<len(roh)<=8_000_000:raise ValueError('Eingebettete Bilddaten erforderlich.')
   try:datei=base64.b64decode(roh,validate=True)
   except (ValueError,binascii.Error):raise ValueError('Ungültige Bildkodierung.') from None
   if not datei or base64.b64encode(datei).decode('ascii')!=roh:raise ValueError('Bildkodierung mehrdeutig.')
   werte[nr]=hashlib.sha256(datei).hexdigest()
  if werte[nr]!=soll:raise ValueError('Das vorhandene Bild entspricht nicht der geprüften Abbildung.')
  aus[aufgabe]=nr
 return aus
