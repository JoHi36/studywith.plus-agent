"""Wählt für kleine Moleküle eine orthografische Ansicht mit getrennten Atomen und nachvollziehbaren Bindungen.
Die Eingabe enthält die fachlich geprüfte Bindungstopologie, die Ansicht dient allein der Darstellung."""
from math import isfinite
def ansicht(orte,bindungen,breite=340,hoehe=180,*,rand=13,zahl=896,radien=None):
 import numpy as np
 def echt(x):return type(x)in(float,int) and isfinite(x)and abs(x)<1e5
 n=len(orte)
 if not 3<=n<=72 or not n-1<=len(bindungen)<=2*n or not all(type(p)in(tuple,list)and len(p)==3 and all(map(echt,p))for p in orte):raise ValueError('Erwarte 3 bis 72 endliche, kartesische Orte und einen Bindungsgraphen.')
 if not all(echt(v) for v in (breite,hoehe,rand)) or not 1<=rand<min(breite,hoehe)/3 or type(zahl)!=int or not 48<=zahl<=4096:raise ValueError('Ausschnitt oder Anzahl der Ansichten außerhalb des verfügbaren Bereichs.')
 if radien is not None and (type(radien)not in (list,tuple) or len(radien)!=n or not all(echt(r)and 1e-5<=r<1e3 for r in radien)):
  raise ValueError('Pro Atom ist ein Radius von 0,00001 bis unter 1000 in denselben Einheiten wie die Orte erforderlich.')
 nachbarn=[set()for _ in orte]
 for k in bindungen:
  if type(k)not in(tuple,list)or len(k)!=2 or any(type(j)!=int or not 0<=j<n for j in k) or k[0]==k[1] or k[1]in nachbarn[k[0]]:raise ValueError('Bindungsgraph enthält einen ungültigen Kontakt.')
  i,j=k;nachbarn[i].add(j);nachbarn[j].add(i)
 alt=set();neu={0}
 while alt!=neu:alt=neu;neu=alt.union(*(nachbarn[i]for i in alt))
 if len(neu)!=n:raise ValueError('Zusammenhängendes Molekül erforderlich.')
 xyz=np.asarray(orte,dtype=float);zentrum=xyz.mean(0);xyz-=zentrum
 i,j=np.triu_indices(n,1)
 if np.min(np.linalg.norm(xyz[i]-xyz[j],axis=1))<.0001:raise ValueError('Doppelte Atomorte.')
 l,r=np.array(bindungen).T
 atom,bond=np.where((np.arange(n)[:,None]!=l[None,:])&(np.arange(n)[:,None]!=r[None,:]))
 u,v=np.triu_indices(len(bindungen),1)
 ok=(l[u]!=l[v])&(l[u]!=r[v])&(r[u]!=l[v])&(r[u]!=r[v]);u=u[ok];v=v[ok]
 def norm(x):return np.sqrt((x*x).sum(-1))
 def kreuz(a,b):return a[...,0]*b[...,1]-a[...,1]*b[...,0]
 beste=None
 for start in range(0,zahl,32):
  idx=np.arange(start,min(zahl,start+32))
  z=(idx+.5)/zahl;s=np.sqrt(1-z*z);t=idx*2.399963229728653
  Z=np.column_stack([s*np.cos(t),s*np.sin(t),z])
  X=np.column_stack([-np.sin(t),np.cos(t),t*0]);Y=np.cross(Z,X)
  a=xyz@X.T;b=xyz@Y.T
  w=.5*np.arctan2(2*(a*b).sum(0),(a*a-b*b).sum(0));co,si=np.cos(w)[:,None],np.sin(w)[:,None]
  rot=np.stack([co*X+si*Y,-si*X+co*Y,Z],axis=1)
  if breite<hoehe:rot=np.stack([-rot[:,1],rot[:,0],rot[:,2]],axis=1)
  p=xyz@rot.transpose(0,2,1);ext=np.ptp(p,axis=1)
  faktor=(np.array([breite-2*rand,hoehe-2*rand])/np.maximum(ext[:,:2],1e-8)).min(1)
  if radien is not None:
   ra=np.array(radien);pixel=ra[None,:,None]
   breiteMitKugeln=(p[:,:,:2]+pixel).max(1)-(p[:,:,:2]-pixel).min(1)
   faktor=(np.array([breite-2*rand,hoehe-2*rand])/breiteMitKugeln).min(1)
  q=p[:,:,:2]*faktor[:,None,None]
  A=q[:,l];B=q[:,r];d=B-A
  kreuzungen=((kreuz(d[:,u],A[:,v]-A[:,u])*kreuz(d[:,u],B[:,v]-A[:,u])<0)&(kreuz(d[:,v],A[:,u]-A[:,v])*kreuz(d[:,v],B[:,u]-A[:,v])<0)).sum(1)
  nah=norm(q[:,i]-q[:,j]);ab=nah.min(1)
  ad=q[:,atom]-A[:,bond];k=d[:,bond]
  f=np.clip((ad*k).sum(-1)/np.maximum((k*k).sum(-1),1e-12),0,1)
  lin=norm(ad-f[:,:,None]*k).min(1)
  wert=ab*.72+lin*.51+np.minimum(nah,18).mean(1)*.07-4.1*kreuzungen
  if radien is not None:
   frei=(nah-(ra[i]+ra[j])[None,:]*faktor[:,None]).min(1)
   flucht=(norm(ad-f[:,:,None]*k)-ra[atom][None,:]*faktor[:,None]).min(1)
   genau=(nah/((ra[i]+ra[j])[None,:]*faktor[:,None])).min(1)
   wert=6*frei+1.2*flucht+30*np.minimum(1.20,genau)+.17*ab+.08*lin-4*(breite+hoehe)*kreuzungen
  h=int(np.argmax(wert))
  if beste is None or wert[h]>beste[0]:
   scale=faktor[h];pos=p[h]*scale;versatz=np.array([breite,hoehe,0])/2-(pos.max(0)+pos.min(0))/2;pos+=versatz
   if radien is not None:
    pos=p[h]*scale
    versatz[:2]=np.array([breite,hoehe])/2-((pos[:,:2]+ra[:,None]*scale).max(0)+(pos[:,:2]-ra[:,None]*scale).min(0))/2
    pos+=versatz
   beste=(wert[h],dict(orte=pos.round(6).tolist(),schwerpunkt=zentrum.tolist(),matrix=rot[h].tolist(),faktor=float(scale),versatz=versatz.tolist(),trennung=round(float(ab[h]),4),linienabstand=round(float(lin[h]),4),kreuzungen=int(kreuzungen[h]),blick=int(idx[h])))
 return beste[1]

def beleg(orte,bindungen,bild,breite=340,hoehe=180,*,radius=5,linie=2,radien=None):
 """Prüft die konkrete Ausgabe erneut mit den gewählten Kugelradien und Bindungsbreiten in Ansichtseinheiten."""
 from math import dist,hypot
 def ok(x):return type(x)in(int,float) and isfinite(x)and abs(x)<1e8
 if type(bild)!=dict or not all(ok(v)and v>0 for v in (radius,linie,breite,hoehe)):raise ValueError('Ungültige Darstellung.')
 a=bild.get('orte')
 if type(a)!=list or len(a)!=len(orte) or not 3<=len(a)<=72 or not all(type(p)in(tuple,list)and len(p)==3 and all(ok(v)for v in p)for ps in (a,orte) for p in ps):raise ValueError('Fehlende oder ungültige Ortsangaben.')
 sc=bild.get('faktor')
 if not ok(sc)or sc<=0:raise ValueError('Ungültige Skalierung.')
 R=bild.get('matrix');m=bild.get('schwerpunkt');t=bild.get('versatz')
 if type(R)!=list or len(R)!=3 or not all(type(w)==list and len(w)==3 and all(map(ok,w))for w in R+[m,t]):raise ValueError('Ungültige Transformation.')
 dot=lambda u,v:sum(x*y for x,y in zip(u,v))
 if any(abs(dot(x,y)-(i==j))>1e-8 for i,x in enumerate(R)for j,y in enumerate(R)):raise ValueError('Die Achsen sind nicht orthonormal.')
 if abs(sum(R[2][k]*(R[0][k-2]*R[1][k-1]-R[0][k-1]*R[1][k-2]) for k in range(3))-1)>1e-8:raise ValueError('Die Ansicht ist gespiegelt.')
 for vor,nach in zip(orte,a):
  u=[x-y for x,y in zip(vor,m)]
  if dist(nach,[dot(u,r)*sc+v for r,v in zip(R,t)])>2e-6:raise ValueError('Die Ansicht stimmt nicht mit den 3D-Koordinaten überein.')
 kanten=set();nb=[set()for _ in a]
 if not len(a)-1<=len(bindungen)<=2*len(a):raise ValueError('Bindungszahl prüfen.')
 for k in bindungen:
  if type(k)not in(tuple,list)or len(k)!=2 or not all(type(i)==int and 0<=i<len(a)for i in k) or k[0]==k[1]or tuple(sorted(k))in kanten:raise ValueError('Bindungen prüfen.')
  i,j=k;nb[i].add(j);nb[j].add(i);kanten.add(tuple(sorted(k)))
 offen={0};besucht=set()
 while offen:
  i=offen.pop();besucht.add(i);offen.update(nb[i]-besucht)
 if len(besucht)!=len(a):raise ValueError('Getrennte Teilmoleküle.')
 rand=min(min(x,y,breite-x,hoehe-y)for x,y,z in a)
 ab=min(dist(p[:2],q[:2])for i,p in enumerate(a)for q in a[:i])
 def d(p,q):return a[p][0]-a[q][0],a[p][1]-a[q][1]
 def abstand(i,j,k):
  u,v=d(j,i);x,y=d(k,i);q=u*u+v*v
  t=0 if q==0 else max(0,min(1,(u*x+v*y)/q))
  return hypot(x-t*u,y-t*v)
 lin=min(abstand(i,j,k)for i,j in kanten for k in range(len(a)) if k!=i and k!=j)
 def seite(i,j,k):
  u,v=d(j,i);x,y=d(k,i)
  return u*y-v*x
 schnitte=sum(seite(i,j,k)*seite(i,j,l)<0 and seite(k,l,i)*seite(k,l,j)<0 for i,j in kanten for k,l in kanten if (i,j)<(k,l) and len({i,j,k,l})==4)
 bef=[]
 # radien in den Einheiten der 3D-Koordinaten, radius und linie in Ansichtseinheiten.
 if radien is None:rad=[radius]*len(a)
 else:
  if type(radien)not in (list,tuple) or len(radien)!=len(a)or not all(ok(u)and 1e-5<=u<1e3 for u in radien):raise ValueError('Pro Atom einen Radius von 0,00001 bis unter 1000 angeben.')
  rad=[u*sc for u in radien]
 freiRand=min(min(x,y,breite-x,hoehe-y)-rad[i]for i,(x,y,z)in enumerate(a))
 freiPaar=min(dist(p[:2],q[:2])-rad[i]-rad[j]for i,p in enumerate(a)for j,q in enumerate(a[:i]))
 freiLinie=min(abstand(i,j,k)-rad[k]-linie/2 for i,j in kanten for k in range(len(a)) if k!=i and k!=j)
 if freiRand<0:bef.append('Rand')
 if freiPaar<0:bef.append('Atome')
 if freiLinie<0:bef.append('Atom auf Bindung')
 if schnitte:bef.append('Kreuzung')
 r=dict(rand=rand,atomabstand=ab,bindungsabstand=lin,kreuzungen=schnitte,hinweise=bef)
 if radien is not None:r['freiraum']=dict(rand=freiRand,paar=freiPaar,linie=freiLinie)
 return r
