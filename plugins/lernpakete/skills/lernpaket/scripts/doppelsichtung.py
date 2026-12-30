"""Lokale Sichtung auf wiederholte Aussagen und ähnliche Prüfhandlungen. Gibt nur Kennungen und Vergleichswerte aus."""
import argparse,hashlib,json,math,re,unicodedata
from collections import Counter,defaultdict
from pathlib import Path
from itertools import chain
def klar(ok,text):
 if not ok:raise ValueError(text)
def abbild(p):
 p=Path(p)
 klar(p.is_file()and 0<p.stat().st_size<=64*2**20,'Lokale Paketgröße prüfen.')
 raw=p.read_bytes()
 def eindeutig(paare):
  klar(len(dict(paare))==len(paare),'Doppelte Schlüssel sind unzulässig.')
  return dict(paare)
 return json.loads(raw,object_pairs_hook=eindeutig),hashlib.sha256(raw).hexdigest()
def index(p):
 klar(type(p)==dict and type(p.get('fragments'))==list and 0<len(p['fragments'])<=10000,'Paket mit 1 bis 10.000 Aufgaben erwartet.')
 a={}
 for f in p['fragments']:
  klar(type(f)==dict,'Aufgabenobjekt erwartet.')
  k=f.get('id')
  klar(type(k)==str and 1<=len(k)<=180 and k.isprintable()and k.strip()==k and k not in a,'Kennungen nicht eindeutig oder unzulässig.')
  s=f.get('stufen',[])
  klar(type(s)==list and len(s)<=2 and all(type(z)==dict for z in s),'Ungültige Stufen.')
  a[k]=f
 return a
def grund(w):
 klar(type(w)==str and len(w)<=12000,'Zu langes oder ungültiges Textfeld.')
 return ' '.join(unicodedata.normalize('NFC',w).casefold().replace('cytosol','zytosol').replace('cytoplas','zytoplas').replace('glycerol','glycerin').translate(str.maketrans('‑‐','--')).split())
stopp=set('über auch wird sind oder eine eines einem einer einen durch diese dieser diesen dieses ihre seine welchen welcher welche welches mehr dann kommt aber wenn kann beim dort bleiben alle kein wäre entsteht erhält warum braucht direkt dabei statt werden steht tritt bleibt liegt jetzt dass zwei drei beide genau viele damit also davon'.split())
def teile(w):
 w=unicodedata.normalize('NFKC',w)
 for t in re.findall(r'[^\W_]+(?:[+−])?',w):
  if t not in stopp and (len(t)>3 or t.isdigit() or t in ('atp','nadh','fad','coa','adp','ldh','rna','dna','gdp','gtp')):
   if len(t)>8:t=re.sub(r'(isch(?:en|em|es|er|e)?|[e]n|er|es|e)$','',t)
   yield t
def woerter(teil):
 s=set(chain.from_iterable(teile(t) for t in teil))
 klar(len(s)<=1100,'Bitte sehr lange Aufgaben gesondert vergleichen.')
 return s
def ablesen(f):
 st=[f]+f.get('stufen',[])
 ziel=grund(f.get('statement',''));titel=grund(f.get('title',''))
 fragen=[grund(v.get('question',''))for v in st]
 loesung=[grund(v.get('solution',''))for v in st if type(v.get('solution'))==str]
 weitere=[]
 def auslesen(v,d=0):
  klar(d<=10 and len(weitere)<=400,'Zu tief verschachtelte oder große Aufgabe.')
  if type(v)==dict:
   for k,x in v.items():
    if k not in ('app','data','id','key','value','code','asset','url','image','html','src','style'):auslesen(x,d+1)
  elif type(v)==list:
   klar(len(v)<=400,'Zu viele Antwortteile.')
   for x in v:auslesen(x,d+1)
  elif type(v)==str:weitere.append(grund(v))
 for eb in st:
  for k in ('options','items','matrix','pairs','groups','expected','fields','material'):
   if k in eb:auslesen(eb[k])
 themen=woerter([ziel]);texte=woerter(fragen);kern=woerter(fragen+loesung+weitere)
 alles=themen|kern|woerter([titel,grund(f.get('explanation',''))])
 return ziel,fragen,(themen,texte,kern,alles)
def sichten(p,vorher=None):
 d=index(p);alt=index(vorher)if vorher is not None else {}
 offen={k for k in d if d[k]!=alt.get(k)}
 v={};n=len(d);umfang=0
 for k,f in d.items():
  klar(sum(len(z)for z in [f.get('statement',''),f.get('explanation',''),f.get('title','')] if type(z)==str)<=24000,'Aufgabentext kürzen.')
  v[k]=ablesen(f);umfang+=len(v[k][2][-1])
  klar(umfang<=700000,'Sehr große Pakete in fachlichen Abschnitten vergleichen.')
 freq=Counter(w for t,q,pools in v.values()for w in pools[-1])
 gew={w:1+math.log((n+1)/(a+1))for w,a in freq.items()}
 klar(sum(a*(a-1)//2 for a in freq.values() if a<=max(20,n*.21))<=20000000,'Zu viele gemeinsame Begriffe. Den Vergleich auf fachliche Teilpakete aufteilen.')
 summen={k:[sum(gew[w] for w in sorted(p))for p in pools]for k,(t,q,pools)in v.items()}
 bereits=defaultdict(list);konkret=defaultdict(list);zaehler=0;hinweise=[]
 def schluessel(z,fragen):
  if len(z)>=18:yield 'z'+z
  for a in set(fragen):
   if len(a)>=26:yield 'q'+a
 for k,(satz,fragen,pools) in v.items():
  oft=Counter()
  for w in sorted(pools[-1]):
   if freq[w]<=max(20,n*.21):
    oft.update(bereits[w]);bereits[w].append(k)
  direkt=set()
  for w in sorted(schluessel(satz,fragen)):
   direkt.update(konkret[w]);konkret[w].append(k)
  paare=direkt|{u for u,b in oft.items()if b>=3}
  for u in sorted(paare):
   if k not in offen and u not in offen:continue
   zaehler+=1
   klar(zaehler<=500000,'Vergleich auf fachliche Teilpakete aufteilen.')
   s2,q2,pp=v[u]
   gleich=len(satz)>=18 and satz==s2
   fragenpaar=[[i+1,j+1]for i,x in enumerate(q2) for j,y in enumerate(fragen) if len(x)>=26 and x==y]
   def naehe(a):
    schnitt=pools[a]&pp[a]
    if len(schnitt)<3:return 0
    return sum(gew[w]for w in sorted(schnitt))/math.sqrt(max(1,summen[k][a]*summen[u][a]))
   x,y,t,g=[naehe(j) for j in range(4)]
   if gleich or fragenpaar or x>=.62 or y>=.64 or t>=.5 or g>=.42 or g>=.30 and max(t,x,y)>=.33:
    merkmale=dict(aussage=round(x,3),fragen=round(y,3),aufgabeninhalt=round(t,3),gesamt=round(g,3))
    hinweise.append(dict(links=u,rechts=k,aussageGleich=gleich,gleicheFrage=fragenpaar,naehe=merkmale))
    klar(len(hinweise)<=16000,'Zu viele ähnliche Aufgaben. Erst gröbere Wiederholungen prüfen.')
 hinweise.sort(key=lambda t:(not t['aussageGleich'],not t['gleicheFrage'],-t['naehe']['gesamt'],t['links'],t['rechts']))
 return dict(aufgaben=n,geprueft=len(offen),paare=hinweise,grenze='Suchhinweise für die didaktische Sichtung. Fehlende Treffer beweisen keine Eigenständigkeit. Keine automatische Löschung.')
if __name__=='__main__':
 a=argparse.ArgumentParser(description=__doc__);a.add_argument('paket',type=Path);a.add_argument('--vorher',type=Path);p=a.parse_args()
 aktuell,hashneu=abbild(p.paket)
 bestand,hashalt=abbild(p.vorher) if p.vorher else (None,None)
 print(json.dumps(dict(sha256=hashneu,vorher=hashalt,**sichten(aktuell,bestand)),ensure_ascii=False,indent=2))
