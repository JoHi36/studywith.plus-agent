"""Kann man das Ziel in der Ausgangsansicht sehen? Unabhängige Projektion vor dem echten Touch-Test."""
from objektblick import pruefen,laden,felder
from pathlib import Path
import math,argparse,json

def sicht(m,netz,kante=184,*,zielbereich=None):
 """Optional den Treffer auf eine Kugel in Tausendsteln der Modellbreite beschränken."""
 if zielbereich is not None and not (type(zielbereich)in (list,tuple) and len(zielbereich)==4 and
   all(type(e)==int and -500<=e<=500 for e in zielbereich) and zielbereich[-1]>0):
  raise ValueError('Zielbereich als x y z Radius in Tausendsteln angeben.')
 teile,_=pruefen(m,netz)
 if type(kante)!=int or not 112<=kante<=360:raise ValueError('112 bis 360 Pixel Kantenlänge verwenden.')
 a,b=map(math.radians,[m['winkel'],m['neigung']])
 sa,ca,sb,cb=math.sin(a),math.cos(a),math.sin(b),math.cos(b)
 dx,dy,dz=[v*30 for v in m['mitte']];s=kante*m['zoom']/3000000
 def proj(x,y,z):
  x-=dx;y-=dy;z-=dz
  t=ca*z-sa*x
  return kante/2+s*(ca*x+sa*z),kante/2+s*(cb*y-sb*t),cb*t+sb*y
 def span(a,b,c):
  return range(max(0,math.ceil(min(a,b,c))),min(kante,1+math.floor(max(a,b,c))))
 np=0;zbuf=[-1e10]*(kante*kante);idbuf=[0]*len(zbuf)
 for (v,_,f),(antwort,_,_) in zip(teile,m['teile']):
  p=[proj(*v[j:j+3])for j in range(0,len(v),3)]
  for i in range(0,len(f),3):
   (x,y,z),(u,vv,w),(r,t,l)=[p[k]for k in f[i:i+3]]
   det=(u-x)*(t-y)-(vv-y)*(r-x)
   if abs(det)<.000001:continue
   xs,ys=span(x,u,r),span(y,vv,t)
   np+=len(xs)*len(ys)
   if np>4400000:raise ValueError('Zu große Zeichenlast für die Sichtprobe.')
   for j in ys:
    for h in xs:
     m1=((t-y)*(h-x)-(r-x)*(j-y))/det
     m2=((u-x)*(j-y)-(vv-y)*(h-x))/det
     if min(m1,m2,1-m1-m2)<-.00001:continue
     d=z+(w-z)*m1+(l-z)*m2;k=j*kante+h
     if d>zbuf[k]:zbuf[k]=d;idbuf[k]=antwort
 n=kante
 if m['ausschnitt']:
  for k,v in enumerate(idbuf):
   if v and math.hypot(2*(k%n)/n-1,2*(k//n)/n-1)>.965:idbuf[k]=0
 # Abstand zur nächsten Fremdfläche im quadratischen Raster, auch zum Bildrand.
 ids=[1 if k==m['ziel'] else 0 for k in idbuf]
 zusatz={}
 if zielbereich is not None:
  u,v,w,r=zielbereich
  cx,cy,cz=proj(u*30,v*30,w*30)
  r2=(r*30)**2
  total=sum(ids)
  # Gleiches Koordinatensystem für die Kugel und den Gewinner des Tiefentests.
  # Ein sichtbarer Fortsatz derselben Antwortgruppe genügt hier nicht.
  for i,treffer in enumerate(ids):
   if treffer and ((i%n-cx)**2+(i//n-cy)**2)/s**2+(zbuf[i]-cz)**2>r2:ids[i]=0
  zusatz=dict(zielbereich=list(zielbereich),antwortPixel=total)
 anzahl=sum(ids)
 for yy in range(1,n-1):
  for xx in range(1,n-1):
   k=yy*n+xx
   if ids[k]:ids[k]=1+min(ids[k-1],ids[k-n-1],ids[k-n],ids[k-n+1])
 for yy in range(n-2,0,-1):
  for xx in range(n-2,0,-1):
   k=yy*n+xx
   if ids[k]:ids[k]=min(ids[k],1+min(ids[k+1],ids[k+n-1],ids[k+n],ids[k+n+1]))
 mx=max(ids);k=ids.index(mx)
 # Alle Alternativen gleichzeitig messen. Ein gut sichtbares Ziel kann durch eine falsche Perspektive die einzige erkennbare Antwort sein.
 sichtbar=[0]*max(i[0]for i in m['teile']);kern=sichtbar[:]
 for i,v in enumerate(idbuf):
  if not v:continue
  sichtbar[v-1]+=1
  if not m['ausschnitt']or(2*(i%n)-n)**2+(2*(i//n)-n)**2<(.83*n)**2:kern[v-1]+=1
 nutzbar=[v+1 for v,z in enumerate(kern)if z>=max(45,n*n//250)]
 return dict(kante=n,ziel=m['ziel'],sichtbarePixel=anzahl,flaechen=sichtbar,kern=kern,erkennbar=nutzbar,auswahlPruefen=len(nutzbar)<2 or m['ziel']not in nutzbar or not anzahl or (zielbereich is not None and 2*mx-1<13),**zusatz,quadrat=max(0,2*mx-1),tippImModell=[k%n,k//n]if anzahl else None)
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__)
 for name in ('auftrag','netz'):p.add_argument(name,type=Path)
 p.add_argument('--kante',default=184,type=int);p.add_argument('--zielbereich',type=int,nargs=4,metavar=('X','Y','Z','R'));a=p.parse_args()
 q=laden(a.auftrag,16384);felder(q,'modell frage loesung')
 s=sicht(q['modell'],laden(a.netz,245760),a.kante,zielbereich=a.zielbereich)
 print(json.dumps(s,ensure_ascii=False))
 if not s['sichtbarePixel']:raise SystemExit('Ziel in Ausgangsansicht verdeckt. Perspektive prüfen.')
 if a.zielbereich and s['quadrat']<13:raise SystemExit('Zielbereich ist schmal. Perspektive und Treffbarkeit vor dem Einsatz prüfen.')
