"""Feste lokale 3D-Ansicht mit direkter Auswahl sichtbarer Objekte. Keine Skripte oder Dateipfade in den Modelldaten."""
from pathlib import Path
import array,argparse,json,base64,binascii,sys
from messband import wort,ganz,felder,fordere
src=Path(__file__).resolve().with_name('szene')
def nett(x,art):
 fordere(type(x)==str and 1<len(x)<110000,'Kompakte Koordinaten als Base64 erwartet.')
 p=array.array(art)
 try:
  daten=base64.b64decode(x,validate=True)
  fordere(base64.b64encode(daten).decode('ascii')==x,'Uneindeutige Kodierung.')
  p.frombytes(daten)
 except (binascii.Error,ValueError) as e:raise ValueError('Ungültiger Zahlenblock.')from e
 if sys.byteorder!='little':p.byteswap()
 return p.tolist()
def formen(netz,zoom):
 fordere(type(netz)==list and 2<=len(netz)<=28,'2 bis 28 Gruppen verwenden.')
 aus=[];breite=0;dreiecke=punkte=0
 for teil in netz:
  fordere(type(teil)==list and len(teil)==3,'Punkte, Normalen und Flächen angeben.')
  v,n,f=(nett(u,t) for u,t in zip(teil,'hbH'))
  fordere(9<=len(v)==len(n) and not len(v)%3 and len(f)>0 and not len(f)%3,'Ungültige Blockgrößen.')
  dreiecke+=len(f)//3;punkte+=len(v)//3
  fordere(punkte<=8300 and dreiecke<=13700,'Zu viele Punkte oder Dreiecke.')
  fordere(max(map(abs,v))<=16500 and max(f)<len(v)//3,'Unzulässige Koordinaten oder Indizes.')
  for i in range(0,len(n),3):
   fordere(112**2<=sum(c*c for c in n[i:i+3])<=129**2,'Ungültige Normale.')
  for i in range(0,len(f),3):
   a,b,c=f[i:i+3];fordere(a!=b and a!=c and b!=c,'Doppelte Indizes in derselben Fläche.')
   for j in range(3):
    z=(v[a*3+j],v[b*3+j],v[c*3+j]);breite+=(max(z)-min(z))**2
  aus.append([v,n,f])
 fordere(breite*(zoom/3000000)**2<105,'Geometrie oder Vergrößerung führt zu hoher Zeichenlast.')
 return aus
def pruefen(m,netz):
 felder(m,'teile mitte winkel neigung weite hoehe zoom ausschnitt ansicht alt einheit kurz ziel fasern merke'+(' namen' if type(m)==dict and 'namen' in m else '')+(' bezug' if type(m)==dict and 'bezug' in m else '')+(' treffraum' if type(m)==dict and 'treffraum' in m else ''))
 if 'treffraum' in m:fordere(1<=ganz(m['treffraum'])<=10,'Treffraum von 1 bis 10 CSS-Pixeln als ganze Zahl angeben.')
 for k,n in [('ansicht',27),('merke',30),('alt',250),('einheit',10),('kurz',31)]:wort(m[k],n)
 for k,a,b in [('winkel',-180,180),('neigung',-90,90),('weite',0,180),('hoehe',0,90),('zoom',60,360)]:
  fordere(a<=ganz(m[k])<=b,'Ungültige Ansicht für '+k)
 fordere(m['weite']+m['hoehe']>0 and abs(m['neigung'])+m['hoehe']<=90,'Blickwinkel kontrollieren.')
 fordere(type(m['mitte'])==list and len(m['mitte'])==3 and all(-500<=ganz(e)<=500 for e in m['mitte']),'Zentrum in Tausendsteln erwartet.')
 fordere(type(m['ausschnitt'])==bool,'Ausschnitt als Wahrheitswert angeben.')
 fordere(type(m['teile'])==list and type(netz)==list and 2<=len(m['teile'])==len(netz)<=28,'Jede Gruppe braucht eine Zuordnung.')
 fordere(type(m['fasern'])==list and len(m['fasern'])==len(netz),'Pro Teil eine Hauptachse oder null angeben.')
 for k in m['fasern']:
  fordere(k is None or type(k)==list and len(k)==3 and all(-1000<=ganz(c)<=1000 for c in k) and sum(c*c for c in k)>0,'Faserrichtung als räumlichen Vektor angeben.')
 z={}
 for t in m['teile']:
  fordere(type(t)==list and len(t)==3 and 0<=ganz(t[0])<=8 and 0<=ganz(t[1])<=4,'Nummer, Farbkennung und kurze Beschreibung angeben.')
  if t[0]:
   w=wort(t[2],120);fordere(z.setdefault(t[0],w)==w,'Eindeutige Kurzbeschreibungen pro Gruppe angeben.')
  else:fordere(t[2]=='','Nicht wählbare Umgebung ohne Antworttext lassen.')
 fordere(2<=len(z)==len(set(z.values())) and sorted(z)==list(range(1,len(z)+1)) and ganz(m['ziel']) in z,'Durchgehende Nummern ab 1 und ein erreichbares Ziel angeben.')
 if 'bezug' in m:
  b=m['bezug']
  fordere(type(b)==list and len(b)==2 and 1<=ganz(b[0])<=len(m['teile']),'Bezug braucht eine vorhandene Gruppe und eine Kurzbezeichnung.')
  fordere(m['teile'][b[0]-1][0]==0,'Nur eine nicht wählbare Orientierungsstruktur markieren.')
  fordere(any(c.isalpha() for c in wort(b[1],6)) and all(c.isalnum() or c in '- ' for c in b[1]),'Kurzen anatomischen Bezug wählen.')
 if 'namen' in m:
  namen=m['namen']
  fordere(type(namen)==list and len(namen)==len(z),'Ein Kurzname pro auswählbarer Gruppe.')
  import unicodedata
  klar={unicodedata.normalize('NFKC',' '.join(wort(t,16).split())).casefold() for t in namen}
  fordere(len(klar)==len(namen) and 'wählen' not in klar and all(any(c.isalpha() for c in n) for n in klar),'Eindeutige, unterscheidbare Kurznamen statt Nummern wählen.')
 return formen(netz,m['zoom']),len(z)
def zahlenfolgen(modelle):
 def d(a):return [v-(a[i-3] if i>=3 else 0)for i,v in enumerate(a)]
 return [[d(v),n,d(f)]for v,n,f in modelle]
def stufe(m,netz,frage,loesung,*,kontur=True):
 wort(frage,163);wort(loesung,590)
 modelle,n=pruefen(m,netz)
 def js(a):return json.dumps(a,ensure_ascii=True,separators=(',',':'),allow_nan=False).replace('<',r'\u003c').replace('>',r'\u003e').replace('&',r'\u0026')
 cfg={k:v for k,v in m.items() if k!='ziel'}
 lade=lambda f:(src/f).read_text(encoding='utf-8')
 basis=lade('basis.js').replace('if(end)end(down);',"if(end&&z==='pointerup')end(down);")
 dreiecke=lade('dreiecke.js')
 if kontur:
  punkt=" const im=document.createElement('canvas');"
  fordere(dreiecke.count(punkt)==1,'Rasterfunktion nicht kompatibel.')
  dreiecke=dreiecke.replace(punkt,lade('kontur.js')+punkt)
 daten=js(modelle);bloecke=js(zahlenfolgen(modelle))
 if len(daten)>len(bloecke)+3500:daten='netzdaten('+bloecke+')';basis=lade('netzdaten.js')+basis
 szene=lade('objektblick.js')
 fordere(szene.count('/* Lagebezug */')==1,'Lagebezug fehlt im Grundmodell.')
 if 'treffraum' in m:
  start=' let k=kennungen[v*seite+u];'
  ende=' if(!k||!interaktiv[k-1])return;'
  fordere(szene.count(start)==1 and szene.count(ende)==1 and szene.index(start)<szene.index(ende),'Auswahlfunktion nicht kompatibel.')
  szene=lade('feintreffer.js')+'\n'+szene[:szene.index(start)]+' const k=feintreffer(kennungen,seite,interaktiv,u,v,m.s*scale,cfg.treffraum);\n'+szene[szene.index(ende):]
 if 'bezug' in m:
  basis=basis+lade('lagehilfe.js')+'\n'
  szene=szene.replace('/* Lagebezug */','lagehilfeB(kennungen,seite,cfg.bezug[0],{s,x,y});')
 html=lade('start.html')+'const cfg='+js(cfg)+',koerper='+daten+';\n'+basis+dreiecke+lade('antwortbild.js')+szene+lade('end.js')
 fordere(len(html.encode())<=265000,'Netz für die Lernansicht weiter reduzieren.')
 return dict(shell='app',stage='large',play=True,question=frage,inputs=[dict(id='x',label='Auswahl',kind='number',min=0,max=n,step=1,start=0,expected=m['ziel'])],solution=loesung,app=html)
def laden(p,n):
 def eindeutig(s):
  fordere(len(s)==len(dict(s)),'Doppelte Schlüssel sind unzulässig.')
  return dict(s)
 with p.open('rb') as f:raw=f.read(n+1)
 fordere(len(raw)<=n,'Datei zu groß.')
 try:return json.loads(raw,object_pairs_hook=eindeutig)
 except RecursionError as e:raise ValueError('Zu tiefe Verschachtelung.')from e
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__)
 for k in ('auftrag','netz','ausgabe'):p.add_argument(k,type=Path)
 a=p.parse_args()
 v=laden(a.auftrag,16384);felder(v,'modell frage loesung')
 s=stufe(v['modell'],laden(a.netz,245760),v['frage'],v['loesung'])
 a.ausgabe.mkdir(parents=True,exist_ok=False)
 (a.ausgabe/'Stufe.json').write_text(json.dumps(s,ensure_ascii=False),encoding='utf-8')
