"""Vergleicht räumliche Ansichten am tatsächlich verfügbaren Platz. Ändert keine Aufgaben oder Modellnetze."""
from blickrahmen import einpassen
from sichtweg import sicht,pruefen,laden,felder,Path,argparse,json

def alternativen(m):
 # Der vorhandene Bewegungsspielraum begrenzt die Blickrichtungen. Keinen weiteren Ausschnitt erzwingen.
 yield m
 richtungen=[(0,30),(0,-30),(30,0),(-30,0),(0,50),(0,-50),(58,0),(-58,0),(30,30),(-30,30),(30,-30),(-30,-30)]
 alt={(m['winkel'],m['neigung'],m['zoom'])}
 for z in [m['zoom'],min(360,round(m['zoom']*1.25)),max(60,round(m['zoom']*.84))]:
  for dx,dy in [(0,0),*richtungen]:
   if abs(dx)>m['weite'] or abs(dy)>m['hoehe']:continue
   x,y=(m['winkel']+dx+180)%360-180,m['neigung']+dy
   h=min(90-abs(y),m['hoehe'])
   if h+m['weite']==0 or (x,y,z) in alt:continue
   alt.add((x,y,z))
   yield {**m,'winkel':x,'neigung':y,'hoehe':h,'zoom':z}

def bewerte(m,netz,kante=160,griff=24,alle=True,*,rand=None):
 if type(kante)!=int or not 112<=kante<=360 or type(griff)!=int or not 12<=griff<=60 or type(alle)!=bool:
  raise ValueError('Modellkante 112 bis 360 CSS-Pixel, Grifffläche 12 bis 60 CSS-Pixel und boolesche Vergleichswahl erwartet.')
 _,anz=pruefen(m,netz)
 feldauswahl=('winkel','neigung','hoehe','zoom')+(('mitte',) if rand is not None else ())
 def probe(v,k):
  s=sicht(v,netz,k)
  return dict(werte={name:v[name] for name in feldauswahl},erkennbar=s['erkennbar'],ziel=s['ziel'],quadrat=s['quadrat'],tipp=s['tippImModell'],kante=k,vergleich=len(s['erkennbar'])==anz,brauchbar=not s['auswahlPruefen'] and (not alle or len(s['erkennbar'])==anz),flaechen=s['kern'])
 def ordnung(a):
  # Zuerst unterscheidbare Alternativen. Danach möglichst kurze Wege zu einem großen Ziel, keine beliebige Vergrößerung.
  v=a['werte'];winkel=abs(v['winkel']-m['winkel']);winkel=min(winkel,360-winkel)
  weg=winkel+abs(v['neigung']-m['neigung'])+abs(v['zoom']-m['zoom'])*60/m['zoom']
  w=a['quadrat']*kante/a['kante'];f=min(a['flaechen'])
  return a['brauchbar'],w>=griff,a['vergleich'],min(w,griff+3),-weg,f
 original=probe(m,kante)
 beginn=probe(einpassen(m,netz,rand=rand),kante) if rand is not None else original
 geeignet=lambda a:a['brauchbar'] and a['quadrat']>=griff
 erg=dict(start=beginn,griffflaeche=griff,alleVergleichen=alle,genuegt=geeignet(beginn),alternativen=[],geprueft=1)
 if rand is not None:erg.update(vorgabe=original,rand=rand)
 if erg['genuegt']:return erg
 klein=min(kante,132)
 liste=[]
 erfasst={(m['winkel'],m['neigung'])}
 for v in alternativen(m):
  if v is m:continue
  try:
   if rand is not None:
    paar=(v['winkel'],v['neigung'])
    if paar in erfasst:continue
    erfasst.add(paar)
    v=einpassen(v,netz,rand=rand)
   s=probe(v,klein)
  except ValueError:continue # Zoom kann das Zeichenbudget überschreiten, der Auftrag wurde oben validiert.
  erg['geprueft']+=1
  if s['quadrat']>0 and s['brauchbar']:liste.append(s)
 # Nur aussichtsreiche Varianten in der exakten Endgröße nachmessen.
 aus=[]
 for a in sorted(liste,key=ordnung,reverse=True)[:8]:
  try:z=probe({**m,**a['werte']},kante) if klein!=kante else a
  except ValueError:continue
  if z['brauchbar'] and ordnung(z)>ordnung(beginn):
   z['genuegt']=geeignet(z);aus.append(z)
 erg['alternativen']=sorted(aus,key=ordnung,reverse=True)[:3]
 return erg

if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__)
 for name in ('auftrag','netz'):p.add_argument(name,type=Path)
 p.add_argument('--kante',type=int,required=True,help='Tatsächliche Seitenlänge des 3D-Bildes in CSS-Pixeln, ohne Randtexte.')
 p.add_argument('--griff',type=int,default=24)
 p.add_argument('--rand',type=int,help='Ganzansicht einpassen. Je Seite 1 bis 14 Prozent Abstand. Die geprüfte Kamera in start.werte übernehmen.')
 p.add_argument('--zwei',action='store_true',help='Ziel und mindestens eine Alternative genügen für die Vorauswahl.')
 a=p.parse_args()
 q=laden(a.auftrag,16384);felder(q,'modell frage loesung')
 ergebnis=bewerte(q['modell'],laden(a.netz,245760),a.kante,a.griff,not a.zwei,rand=a.rand)
 print(json.dumps(ergebnis,ensure_ascii=False,indent=2))
 if not ergebnis['genuegt']:raise SystemExit('Ausgangsansicht prüfen. Empfehlungen vor Einsatz fachlich und durch echte Berührung beurteilen.')
