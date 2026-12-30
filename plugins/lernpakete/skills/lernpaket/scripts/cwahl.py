"""Wählbare C mit belegter H-Zahl. Zahlen nur bei geprüfter Kette, sonst Buchstaben."""
from messband import fordere,felder,ganz
def eindeutig(s,ziel):
 """Konservative Schranke. Liefert keinen Nachweis chemischer Ungleichwertigkeit."""
 a=s['atome'];adj=[[]for t in a];farben=[t[0]for t in a]
 for i,j,w in s['bindungen']:
  adj[i].append((j,w));adj[j].append((i,w))
 for t in range(len(a)):
  codes=[(farben[i],tuple(sorted((w,farben[j])for j,w in liste)))for i,liste in enumerate(adj)]
  sortiert={t:n for n,t in enumerate(sorted(set(codes)))}
  neu=[sortiert[k]for k in codes]
  if len(set(farben))==len(sortiert):break
  farben=neu
 return farben.count(farben[ziel])==1

def gruppen(d,auftrag,n):
 felder(auftrag,'anzahl beim')
 s=d['stoff'];orte=d['orte'];kette=d.get('kette',False)
 h=auftrag['anzahl'];beim=auftrag['beim']
 fordere(type(beim)==str and beim in ('auswahl','loesung'),'H-Zahlen bei Auswahl oder erst mit der Lösung zeigen.')
 fordere(d['element']=='C' and type(h)==list and len(h)==len(orte),'H-Zahl für jede wählbare C-Stelle angeben.')
 for k,z in enumerate(orte):
  i=z['atom'];val=sum(w for u,v,w in s['bindungen']if i in(u,v))
  fordere(0<=ganz(h[k])<=3 and val+h[k]==4,'Widerspruch zwischen Quelle und Valenz am C.')
  name='C'+str(k+1) if kette else 'Stelle '+chr(65+k)
  fordere(z['merkmal']==name,'Nur überprüfte Kettennummern oder neutrale Buchstaben verwenden.')
 fordere(eindeutig(s,orte[n-1]['atom']),'Ziel ist durch die Bindungsumgebung nicht eindeutig. Stelle einen anderen Vergleich.')
 return dict(anzahl=list(h),beim=beim)

def stufe(rohdaten,*,sha256,cid,formel,beschreibung,titel,kurz,frage,loesung,ziel,kette=None,beim='loesung'):
 """ziel ist der nullbasierte Index im Schweratommodell. kette enthält alle C in fachlicher Reihenfolge."""
 from pubchem import lesen,modell
 from atomziel import stufe as baue
 q=lesen(rohdaten,sha256=sha256,cid=cid,formel=formel)
 s=modell(rohdaten,sha256=sha256,cid=cid,formel=formel,beschreibung=beschreibung)
 ids=[i for i,t in enumerate(s['atome'])if t[0]=='C']
 fordere(2<=len(ids)<=9 and ganz(ziel)in ids,'Zwei bis neun C und den eindeutigen Index des gesuchten C angeben.')
 reihe=kette is not None
 if reihe:
  fordere(type(kette)==list and len(kette)==len(ids) and sorted(ganz(i)for i in kette)==ids,'Alle C genau einmal in korrekter Reihenfolge angeben.')
  ids=list(kette)
 h=[];orte=[]
 for k,i in enumerate(ids):
  a=q['schwer'][i]
  h.append(sum(q['atome'][u+v-a][0]=='H' for u,v,w in q['bindungen'] if a in (u,v)))
  orte.append(dict(atom=i,merkmal='C'+str(k+1) if reihe else 'Stelle '+chr(65+k)))
 m=dict(stoff=s,orte=orte,ziel=ids.index(ziel)+1,titel=titel,kurz=kurz,cH=dict(beim=beim,anzahl=h))
 if reihe:m['kette']=True
 return baue(m,frage,loesung)
