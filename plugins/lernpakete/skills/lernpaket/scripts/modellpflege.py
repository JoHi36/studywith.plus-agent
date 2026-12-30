"""Nur geprüfte Mini-App-Programme in bestehenden Aufgaben austauschen.
Keine Codeausführung und kein Upload. Eine geänderte App braucht eine neue Prüfung.
"""
from copy import deepcopy
from kapitelbau import fest,inhalt,code,baum,validate,kapitel,index,abhaengig

def modellpflege(basis,teil,plan):
 """plan ist {Aufgaben-ID: (alter Aufgaben-Hash, neuer Aufgaben-Hash)} mit code aus kapitelbau.
 Beide Prüfsummen aus separat gesichteten Unterlagen beziehen. Paketkopf, Medien,
 Kapitelpfade und jedes Aufgabenfeld außerhalb der drei app-Zeichenketten bleiben erhalten.
 """
 validate(basis)
 validate(teil)
 def kopf(p):return {k:v for k,v in p.items()if k not in ('sections','assets','fragments')}
 fest(inhalt(kopf(basis))==inhalt(kopf(teil)),'Abweichender Paketkopf.')
 for p in (basis,teil):
  fest([a['id']for a in p['fragments']]==[i for c in baum(p['sections'])for i in c.get('fragments',[])],'Abweichende Reihenfolge.')
 fest(isinstance(plan,dict) and plan,'Prüfplan fehlt.')
 ziel=deepcopy(basis);bekannt=index(ziel['fragments']);pfad=kapitel(ziel);ort=kapitel(teil)
 ids=[f['id']for f in teil['fragments']]
 fest(set(ids)==set(plan) and ids==[f['id']for f in ziel['fragments']if f['id']in plan],'Die Kennungen passen nicht zum Plan oder zur Reihenfolge.')
 assets=index(ziel.get('assets',[]));medien=index(teil.get('assets',[]))
 for i,m in medien.items():
  fest(i in assets and inhalt(m)==inhalt(assets[i]),'Abweichende Mediendaten.')
 nachweis=[]
 for f in teil['fragments']:
  i=f['id'];alt=bekannt[i];v=plan[i];a=code(alt);b=code(f)
  fest(isinstance(v,(tuple,list))and list(v)==[a,b] and a!=b,'Checksummen oder Änderung stimmen nicht.')
  fest(inhalt(pfad[i])==inhalt(ort[i]),'Anderer Kapitelpfad.')
  gebraucht,extern=abhaengig(f,assets.keys())
  fest(not extern and all(x in medien for x in gebraucht),'Externe oder fehlende Medien.')
  fest(f.get('shell')==alt.get('shell')=='app','Nur Mini-Apps sind zulässig.')
  stufen=[]
  for n,(x,y)in enumerate(zip([alt,*alt['stufen']],[f,*f['stufen']],strict=True),1):
   fest(all(isinstance(q['app'],str) and q['app'].strip()for q in (x,y)),'Keine gültige Programmzeichenkette.')
   if x['app']!=y['app']:
    stufen.append(n)
    x['app']=y['app']
  fest(stufen and inhalt(alt)==inhalt(f),'Eine Angabe außerhalb der Modellprogramme weicht ab.')
  nachweis.append(dict(id=i,alt=a,neu=b,stufen=stufen))
 validate(ziel)
 return ziel,dict(basis=code(basis),ergebnis=code(ziel),gruppe=code(teil),geaendert=nachweis,
  grenze='Nur Inhaltsabgleich. Skriptprüfung, Gegenprobe, Bedienung aller Stufen, Umfeld und Rücklesen separat nachweisen.')
