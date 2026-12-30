"""Freie Sicht auf alle Kontaktatome eines lokal geprüften Metallzentrums.
Ändert die Ansicht durch eine gemeinsame Drehung, weder Abstände noch Bindungen.
"""
import argparse,json,math
from pathlib import Path
from itertools import combinations
from copy import deepcopy
from messband import laden,felder,fordere,ganz
from metallort import pruefen,radien,Sichtfehler

def drehung(a,b,c):
 ca,sa,cb,sb,cc,sc=math.cos(a),math.sin(a),math.cos(b),math.sin(b),math.cos(c),math.sin(c)
 return [[cc*cb,cc*sb*sa-sc*ca,cc*sb*ca+sc*sa],
         [sc*cb,sc*sb*sa+cc*ca,sc*sb*ca-cc*sa],
         [-sb,cb*sa,cb*ca]]

def drehen(koordinaten,mat):
 (a,b,c),(d,e,f),(g,h,k)=mat
 return [(a*x+b*y+c*z,d*x+e*y+f*z,g*x+h*y+k*z)for x,y,z in koordinaten]

def messen(xyz,r,ids,ziel,platz,cyano=()):
 links,rechts,oben,unten=math.inf,-math.inf,math.inf,-math.inf
 for (x,y,z),t in zip(xyz,r):
  links=min(links,x-t);rechts=max(rechts,x+t);oben=min(oben,y-t);unten=max(unten,y+t)
 s=min(platz[0]/(rechts-links),platz[1]/(unten-oben))
 eng=nah=math.inf
 for i,j in combinations(ids,2):
  d=math.hypot(xyz[i][0]-xyz[j][0],xyz[i][1]-xyz[j][1])*s
  eng=min(eng,d)
  if i==ziel or j==ziel:nah=min(nah,d)
 frei=1000
 for i in ids:
  x,y,z=xyz[i]
  for j,(u,v,w)in enumerate(xyz):
   if j!=i and w+.79*r[j]>=z+.79*r[i]:
    frei=min(frei,(math.hypot(x-u,y-v)-r[j])*s)
 if cyano:
  # Im Player werden die beiden Radien für eine Dreifachbindung kleiner.
  # Die Einpassung wird vor dieser Anpassung berechnet.
  zwei=list(r);zwei[cyano[0]]=.354;zwei[cyano[1]]=.385
  for i in ids:
   x,y,z=xyz[i]
   for j,(u,v,w)in enumerate(xyz):
    if j!=i and w+.79*zwei[j]>=z+.79*zwei[i]:
     frei=min(frei,(math.hypot(x-u,y-v)-zwei[j])*s)
 # Auch nicht auswählbare Nachbarn sollen im Startbild eigene Konturen behalten.
 abdeckung=1.16
 for i in ids:
  x,y,z=xyz[i]
  for j,(u,v,w)in enumerate(xyz):
   if j!=i:abdeckung=min(abdeckung,math.hypot(x-u,y-v)/(r[i]+r[j]))
 return eng,nah,frei,abdeckung

def suche(m,*,platz=(226,125),schwerpunkt=False):
 """Gibt einen unverbindlichen Vorschlag und Messwerte für die verfügbare Modellfläche in CSS-Pixeln zurück."""
 fordere(type(platz)in (tuple,list)and len(platz)==2 and all(80<=ganz(w)<=4096 for w in platz),'Nutzbare Modellfläche als Breite und Höhe angeben.')
 fordere(type(schwerpunkt)is bool,'Schwerpunkt muss ein Wahrheitswert sein.')
 try:pruefen(m)
 except Sichtfehler:pass
 atome=m['atome'];z=m['metall'];ids=[u['atom']for u in m['orte']];ziel=ids[m['ziel']-1]
 koord=[(x-atome[z][1],y-atome[z][2],v-atome[z][3])for e,x,y,v in atome]
 rad=[radien[t[0]]for t in atome];cyano=m.get('cyano',[])
 # Bei mehr Platz trotzdem die Mindestabstände des regulären Prüfers einhalten.
 feld=(min(226,platz[0]),min(125,platz[1]))
 def messung(w,box):
  return messen(drehen(koord,drehung(*w)),rad,ids,ziel,box,cyano)
 w0=(*m['blick'],0)
 vorher=messung(w0,feld)
 wahl=None;guete=None;anzahl=0
 def probiere(w):
  nonlocal wahl,guete,anzahl
  anzahl+=1
  eng,nah,frei,rand=messung(w,feld)
  if eng<24 or frei<3.5:return
  # Vergleichbare Atome immer erreichbar halten. Die Lösung nur auf ausdrücklichen Wunsch betonen.
  punkte=(eng+23*min(1.05,rand)+.33*min(14,frei)+(.82*min(60,nah)if schwerpunkt else 0),eng,min(frei,40))
  if guete is None or punkte>guete:wahl=w;guete=punkte
 probiere(w0)
 for n in range(256):
  # Gleichmäßig verteilte Blickrichtungen. Die Halbdrehung genügt für rechteckige Ausschnitte.
  a=n*math.pi*(3-math.sqrt(5));b=math.asin(2*(n+.5)/256-1)
  for j in range(6):probiere((a,b,j*math.pi/6))
 for schwelle in (.175,.09,.04,.018,.009,.004):
  if wahl is None:break
  a,b,c=wahl
  for u in (-schwelle,0,schwelle):
   for v in (-schwelle,0,schwelle):
    for w in (-schwelle,0,schwelle):probiere((a+u,b+v,c+w))
 fordere(wahl is not None,'Keine ausreichend freie Startansicht gefunden. Ausschnitt fachlich sinnvoll verkleinern und erneut prüfen.')
 matrix=drehung(*wahl)
 out=deepcopy(m)
 out['atome']=[[t[0],*v]for t,v in zip(atome,drehen(koord,matrix))]
 out['blick']=[0,0]
 pruefen(out)
 def daten(werte):return dict(mindestabstand=werte[0],zielabstand=werte[1],sichtreserve=werte[2],kontur=werte[3])
 return out,dict(matrix=matrix,ursprung=atome[z][1:],versuche=anzahl,prueffeld=list(feld),vorher=daten(vorher),vorschlag=daten(messung(wahl,feld)),modellflaeche=list(platz),tatsaechlich=daten(messung(wahl,platz)))
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('auftrag',type=Path);p.add_argument('ausgabe',type=Path)
 p.add_argument('--platz',nargs=2,type=int,default=[226,125]);p.add_argument('--schwerpunkt',action='store_true');a=p.parse_args()
 d=laden(a.auftrag);felder(d,'modell frage loesung')
 from metallort import stufe
 neu,befund=suche(d['modell'],platz=a.platz,schwerpunkt=a.schwerpunkt)
 stufe(neu,d['frage'],d['loesung'])
 a.ausgabe.mkdir(parents=True,exist_ok=False)
 for name,v in [('Vorschlag',dict(d,modell=neu)),('Abstaende',befund)]:
  (a.ausgabe/(name+'.json')).write_text(json.dumps(v,ensure_ascii=False,allow_nan=False,indent=2),encoding='utf-8')
