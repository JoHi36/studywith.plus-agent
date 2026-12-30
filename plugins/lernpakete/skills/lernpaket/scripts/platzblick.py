"""Priorisiert die mobile Sichtprüfung. Liest Texte und Größen, startet keinen eingebetteten Code."""
import argparse,json,re,hashlib,unicodedata
from pathlib import Path
from pruefen import read
import base64,math
from bildmass import mass
def bildhoehe(a):
 if not a or not isinstance(a.get('data'),str) or len(a['data'])>534000:return 0
 try:
  buf=base64.b64decode(a['data'],validate=True)
  if a.get('type')=='image/svg+xml':
   m=re.search(rb'\bviewBox\s*=\s*["\']([0-9., +\-]{7,88})["\']',buf[:3200])
   if not m:return 148
   _,_,w,h=map(float,m[1].replace(b',',b' ').split())
  else:w,h=mass(buf,a['type'])
  if not (0<w<=100000 and 0<h<=100000):return 148
  return min(320,math.ceil(270*h/w))
 except (ValueError,TypeError,KeyError,OverflowError):return 148
def fragezeilen(s):
 n=1;w=0
 for wort in s.split():
  breite=laenge(wort)
  if w>0 and w+breite>195:
   n+=1;w=0
  w+=breite+5
 return n
def laenge(s):
 if isinstance(s,dict):s=s.get('text','')
 if not isinstance(s,str):return 0
 return sum(0 if unicodedata.combining(c) else 4 if c in 'iIl!. ,·:jtfr' else 12 if c in 'MwWmÖÜ' or ord(c)>4095 else 9 if c.isupper() else 8 for c in s)
def fluss(werte,breit):
 rows=1;w=0
 for t in werte:
  l=min(26+laenge(t),breit)
  if l+w>breit:rows+=1;w=0
  w+=l+8
 return rows
def plaetze(p):
 gefahr=[]
 bilder={a['id']:a for a in p.get('assets',[])if a.get('id')}
 for f in p['fragments']:
  for nr,t in enumerate([f,*f.get('stufen',[])],1):
   def hinweis(grund,stelle,wert):
    gefahr.append(dict(id=f['id'],stufe=nr,grund=grund,element=stelle,messung=wert))
   if t.get('shell', f.get('shell'))=='app':
    felder=[a for a in t.get('inputs',[]) if a.get('kind')=='number']
    if len(felder)>1:
     for n,a in enumerate(felder,1):
      zeichen=max(laenge(str(a.get(k,''))) for k in ('min','max','expected','start'))
      wort=laenge(a.get('label',''))
      # In zwei Spalten belegen Beschriftung, äußerster Wert und korrigierter Wert die Breite.
      bedarf=wort+max(zeichen,laenge('richtig'))+16
      if bedarf>124 or wort>72:
       hinweis('Regler mit Korrektur nebeneinander testen. Fachbegriff gegebenenfalls im Schaubild erläutern.',f'Feld {n} · Platzbedarf geschätzt in px',bedarf)
    continue
   woerter=re.findall(r'[^\s/‑–—-]+',t.get('question',''))
   laengstes=max([0]+[laenge(w) for w in woerter])
   if laengstes>188:hinweis('Frage mit langem Fachbegriff','Wortbreite vor Vergrößerung in px',laengstes)
   m=t.get('matrix',{})
   if m.get('one') and len(m.get('columns',[]))==2:
    breit=max(laenge(x) for x in m['columns'])
    if breit>50:hinweis('Zweiteilige Sortieraufgabe mit schmalen Schaltflächen','Breite des Spaltentitels geschätzt in px',breit)
   form=t.get('form')
   if form in ('pairs','groups'):
    if form=='pairs':
     tabelle=[p[a] for p in t['pairs'] for a in ('left','right')]
     grenze=83
    else:
     tabelle=[g['name'] for g in t['groups']]
     grenze=round((264-8*len(tabelle))/max(1,len(tabelle)))-14
    breit=max([0]+[max([0]+[laenge(z) for z in v.split()]) for v in tabelle if isinstance(v,str)])
    if breit>grenze:hinweis('Fachwort in schmaler Spalte','Wortbreite geschätzt in px',breit)
    if form=='groups' and (max([0]+[len(g['items']) for g in t['groups']])>=3 and max([0]+[laenge(l) for l in tabelle])>86 or len(tabelle)>3):
     hinweis('Platz der letzten Karten beim Sortieren','Spalten',len(tabelle))
   if t.get('targets') and not t.get('point'):
    items=[x.get('name','') for x in t['targets']]+t.get('distractors',[])
    zeilen=fluss(items,264)
    if zeilen>=4 or len(items)>=7:hinweis('Beschriftung nahe der Bestätigung','Zeilen geschätzt',zeilen)
   asset=[x.get('asset') for x in t.get('material',[]) if isinstance(x,dict) and x.get('show')=='image']
   if f.get('image',{}).get('at')=='task':asset.append(f['image'].get('asset'))
   hoch=sum(bildhoehe(bilder.get(i)) or 148 for i in asset)
   q=fragezeilen(t.get('question',''))
   if t.get('shell', f.get('shell'))=='enter' and hoch and q*26+hoch+76>402:
    hinweis('Eingabe unter der Abbildung nahe der Bestätigung','Gesamthöhe geschätzt in px',q*26+hoch+76)
   if t.get('options'):
    v=sum(max(1,laenge(x)/200) for x in t['options'])
    if q*26+v*27+29*len(t['options'])+(hoch or (148 if t.get('material') else 0))>357:
     hinweis('Antworten und Frage beanspruchen viel Höhe','Optionen',len(t['options']))
 return gefahr
def bericht(src):
 p=read(src);m=plaetze(p)
 return dict(sha256=hashlib.sha256(Path(src).read_bytes()).hexdigest(),auswahl=list(dict.fromkeys(x['id'] for x in m)),hinweise=m,grenze='Schätzung zur Priorisierung. Die Playeransicht bei 320 Pixeln entscheidet. Ein fehlender Hinweis ist keine Freigabe.')
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('datei',type=Path);z=p.parse_args()
 print(json.dumps(bericht(z.datei),ensure_ascii=False,indent=2))
