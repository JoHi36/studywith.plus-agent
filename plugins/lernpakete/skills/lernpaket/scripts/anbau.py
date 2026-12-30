"""Neues Material unter bestehenden Kapitel-IDs ergänzen. Führt keinen Upload aus.
Erstellt einen beschränkten Änderungsvorschlag für edit_package und prüft das Ergebnis.
"""
import base64, json, hashlib, re
from copy import deepcopy
from collections import Counter
from delta import kapitel, index, abhaengig
from bestand import stand, check
from pruefen import validate
def teilbaum(p):
 for c in p.get('sections',[]):
  yield c
  yield from teilbaum(c)
def identisch(a,b,hinweis):
 check(json.dumps(a,ensure_ascii=False,sort_keys=True)==json.dumps(b,ensure_ascii=False,sort_keys=True),hinweis)
def bestaetigtes_bild(alt,r):
 """Daten, Schlüssel, Format und Alternativtext müssen identisch bleiben.
 Einzige lokale Ergänzung darf der bisher für das gesamte Paket hinterlegte Quellennachweis sein.
 """
 bild=index(alt.get('assets',[])).get(r['id'])
 if bild is None:return False
 if bild==r:return True
 return 'credit' not in bild and bool(alt.get('origin')) and {**bild,'credit':alt['origin']}==r

def bildplan(alt,v,probe,plan):
 """Prüft die Ersetzung aller Nutzungen einer fehlerhaften Abbildung. Nichts aus der Sicherung verändern."""
 if plan is None:return {}
 check(type(plan)==dict and len(plan)>0,'Bildplan nicht eindeutig')
 vorher=index(alt.get('assets',[]));nachher=index(v.get('assets',[]));test=index(probe.get('assets',[]))
 quelle=index(alt['fragments']);ziel=index(v['fragments']);versuch=index(probe['fragments'])
 def hashbild(r):
  daten=base64.b64decode(r['data'],validate=True)
  check(len(daten)>0,'Quelle mit Bildern sichern')
  return hashlib.sha256(daten).hexdigest()
 check(set(plan)==vorher.keys()-nachher.keys(),'Abweichung zwischen Bildplan und entfallenen Referenzen')
 for key,reg in plan.items():
  check(type(reg)==dict and set(reg)=={'neu','grund','nutzungen','vorherSha','nachherSha'},'Bildplan enthält falsche Felder')
  neu=reg['neu'];nutzer=reg['nutzungen'];grund=reg['grund']
  check(type(grund)==str and 25<=len(grund.strip())<=500 and not any(ord(q)<32 for q in grund),'Grund des Bildwechsels angeben')
  check(type(neu)==str and neu in nachher and neu in test and neu not in vorher,'Ersatz muss ein neues geprüftes Medium sein')
  check(key not in test and key not in nachher,'Altmedium wurde noch verwendet')
  check(nachher[neu]==test[neu] and all(type(test[neu].get(k))==str and test[neu][k].strip()for k in ('alt','credit')),'Abbildung im Test oder Bildnachweis fehlt')
  check(hashbild(vorher[key])==reg['vorherSha']and hashbild(nachher[neu])==reg['nachherSha']and reg['vorherSha']!=reg['nachherSha'],'Eindeutige Byte-Nachweise fehlen')
  ist=[t for t in quelle if key in abhaengig([quelle[t]],vorher.keys())[0]]
  check(type(nutzer)==list and nutzer and nutzer==ist,'Alle betroffenen Aufgaben in ursprünglicher Reihenfolge nennen')
  for k in nutzer:
   check(k in ziel and k in versuch and ziel[k]==versuch[k],'Die betroffene Aufgabe fehlt in der Spielprobe')
   x=quelle[k].get('image')
   check(type(x)==dict and x.get('asset')==key and x.get('at')=='answer','Nur die bisherige Lösungsabbildung austauschen')
   check(dict(x,asset=neu)==ziel[k].get('image'),'Ersatz muss am gleichen Ort gezeigt werden')
   check(key not in abhaengig([{t:e for t,e in quelle[k].items()if t!='image'}],vorher.keys())[0],'Altbild auch an anderer Stelle verwendet')
  check(key not in abhaengig(v['fragments'],vorher.keys()|nachher.keys())[0],'Altbild noch in der Endfassung referenziert')
 return deepcopy(plan)
def bestandsteil(alt,v,probe,*,bildtausch=None):
 plan=bildplan(alt,v,probe,bildtausch)
 q=deepcopy(alt);k=deepcopy(v)
 pruef=index(probe.get('assets',[]));ergaenzt=[]
 for x in q.get('assets',[]):
  tag=x['id']
  if tag not in pruef:continue
  check(bestaetigtes_bild(alt,pruef[tag]),'Verändertes Bild im Prüfteil '+tag)
  ziel=index(k.get('assets',[]))[tag]
  identisch(x,ziel,'Bestandsbild verändert')
  if x!=pruef[tag]:
   ergaenzt.append(tag)
   x['credit']=ziel['credit']=pruef[tag]['credit']
 if plan:q['assets']=[x for x in q['assets']if x['id']not in plan]
 bericht=stand(q,k,{**v,**{key:probe[key] for key in ('sections','assets','fragments')}})
 if plan:
  bericht.update(bildtausch=plan,medien_vorher=len(alt.get('assets',[])))
 bericht['nurLokalAusPaketquelleErgaenzt']=ergaenzt
 return bericht

def bauen(alt,teil,nach=None,ersatz=(),*,loesungsbilder=None,bildtausch=None):
 """Erhält sämtliche Kapitel sowie bestehende Einträge, außer ausdrücklich benannten Ersetzungen.
 nach ordnet eine neue Aufgaben-ID einer bereits im selben Kapitel vorhandenen ID zu.
 Mehrere Ergänzungen am gleichen Ort werden in der Reihenfolge des Teils eingefügt.
 loesungsbilder kann einzeln Aufgaben-ID und vorhandene Bild-ID für den Wechsel von Aufgabe zu Lösung benennen.
 """
 validate(teil)
 if bildtausch is not None:check(type(bildtausch)==dict and bool(bildtausch)and all(type(r)==dict and type(r.get('nutzungen'))==list and set(r['nutzungen'])<=set(ersatz)for r in bildtausch.values()),'Nur ausdrücklich benannte Ersetzungen im Bildplan')
 plan=bildtausch or {}
 nach=nach or {}
 for name in ('format','version','id','origin','title'):
  identisch(teil.get(name),alt.get(name),'Anderer Paketkopf bei '+name)
 check('terms' not in teil or not teil['terms'] or teil['terms']==alt.get('terms'),'Begriffe separat bearbeiten')
 check(not set(teil)-{'format','version','id','origin','title','terms','sections','assets','fragments'},'Zusätzliche Paketfelder separat prüfen')
 v=deepcopy(alt)
 altIds=index(alt['fragments']);tags=index(teil['fragments']);a=kapitel(alt);b=kapitel(teil)
 check(len(set(ersatz))==len(ersatz) and set(ersatz)==tags.keys()&altIds.keys(),'Ersetzungen einzeln freigeben. Überschneidung prüfen.')
 check(set(nach)<=tags.keys()-altIds.keys(),'Ziel ist nicht neu.')
 bilder={} if loesungsbilder is None else loesungsbilder
 check(type(bilder)==dict and set(bilder)<=set(ersatz) and all(type(b)==str and b for b in bilder.values()),'Nur Bildkennungen gezielt ersetzter Aufgaben zulassen')
 kap=list(teilbaum(v));ziel=index(kap)
 check(len(kap)==len(ziel) and list(a)==list(altIds) and list(b)==list(tags),'Kapitel, Verknüpfungen und Reihenfolge prüfen')
 bestaende=index(v.get('assets',[]));medien=[]
 for r in teil.get('assets',[]):
  if r['id'] not in bestaende:medien.append(deepcopy(r))
  else:check(bestaetigtes_bild(alt,r),'Ersetzung eines Bestandsmediums unzulässig.')
 cmds=[]
 if medien:
  v.setdefault('assets',[]).extend(medien)
  cmds.append({'art':'bilder_hinzufuegen','assets':medien})
 fort={}
 for k,f in tags.items():
  c=b[k][-1];cid=c['id']
  check(cid in ziel and ziel[cid].get('title')==c.get('title'),'Unbekannter oder geänderter Kapitelname '+cid)
  if k in altIds:
   check(a[k][-1]['id']==cid and altIds[k]!=f,'Verschoben oder ungeändert '+k)
   for field in ('sources','origin','image'):
    if field=='image' and any(k in r['nutzungen'] for r in plan.values()):
     check(k not in bilder,'Ersatz und Verschieben nicht kombinieren')
     continue
    if field=='image' and k in bilder:
     x=altIds[k].get(field)
     check(type(x)==dict and x.get('at')=='task' and x.get('asset')==bilder[k] and bilder[k] in bestaende,'Abbildung im Bestand nicht eindeutig '+k)
     identisch(dict(x,at='answer'),f.get(field),'Nur unveränderte Abbildung zur Lösung verschieben '+k)
    elif field in altIds[k]:identisch(altIds[k][field],f.get(field),'Herkunft oder Abbildung nicht erhalten '+k)
   cmds.append({'art':'fragment_ersetzen','fragment':deepcopy(f)})
  else:
   zeile=ziel[cid].get('fragments',[])
   check(zeile,'Neuer Abschnitt erfordert eine gesonderte Prüfung '+cid)
   g=nach.get(k);key=(cid,g)
   check(g is None or g in altIds,'Die Positionsangabe muss auf eine bisherige Aufgabe verweisen.')
   davor=fort.get(key,g if g is not None else zeile[-1])
   check(davor in zeile,'Anker gehört nicht zum Zielkapitel '+k)
   zeile.insert(zeile.index(davor)+1,k)
   fort[key]=k
   if cmds and cmds[-1]['art']=='fragmente_hinzufuegen' and cmds[-1]['kapitel']==cid and cmds[-1]['fragmente'][-1]['id']==davor:
    cmds[-1]['fragmente'].append(deepcopy(f))
   else:cmds.append({'art':'fragmente_hinzufuegen','kapitel':cid,'nach':davor,'fragmente':[deepcopy(f)]})
 check(0<len(cmds)<=200,'Anzahl der Änderungen prüfen')
 daten={**altIds,**tags}
 v['fragments']=[deepcopy(daten[k]) for k in kapitel(v)]
 gebraucht,extern=abhaengig(v['fragments'],index(v.get('assets',[])).keys())
 if plan:
  check(set(plan)==bestaende.keys()-gebraucht,'Unbeabsichtigter Bildwechsel')
  v['assets']=[x for x in v['assets']if x['id']not in plan]
 check(gebraucht==index(v.get('assets',[])).keys(),'Medienverlust möglich')
 # Den vollständigen Kopf einschließlich ursprünglichem Glossar für die Bestandsprüfung übernehmen.
 # Jede neue Aufgabe muss genau so geprüft vorliegen. Positionen im Ausschnitt folgen dem Gesamtband.
 frei=deepcopy(teil)
 frei['fragments']=[deepcopy(tags[k]) for k in kapitel(v) if k in tags]
 frei['sections']=[dict(id=s['id'],title=s.get('title',''),fragments=[k for k in s['fragments'] if k in tags]) for s in kap if any(k in tags for k in s.get('fragments',[]))]
 beleg=bestandsteil(alt,v,frei,bildtausch=bildtausch)
 check(not beleg.get('externeMedienInPruefung'),'Externe Medien gesondert prüfen')
 check(all(k in index(frei.get('assets',[])) for k in abhaengig(frei['fragments'],gebraucht)[0]),'Abhängigkeiten im Teil fehlen')
 beleg['glossar']=dict(eintraege=len(v.get('terms',[])),geprueft=teil.get('terms')==alt.get('terms'))
 beleg['externeMedienImBestand']=extern
 beleg['aenderungen']=len(cmds)
 if bilder:beleg['zielgenauZurLoesung']=dict(bilder)
 return v,frei,cmds,beleg

def ruecklauf(soll,ist,*,mehrfach=False):
 """Mehrfachverwendung nur bei belegter Zusammenführung identischer Medien zulassen."""
 check(type(mehrfach)==bool,'Mehrfachverwendung ausdrücklich freigeben.')
 if mehrfach:
  from mediengleich import vergleichen
  return vergleichen(soll,ist,_streng)
 return _streng(soll,ist)
def _streng(soll,ist):
 """Löst ausschließlich nachweislich inhaltsgleiche Medienkennungen auf. Aufgabe und Reihenfolge bleiben streng."""
 def signatur(obj):
  q=dict(obj);q.pop('id')
  q['data']=hashlib.sha256(base64.b64decode(q['data'],validate=True)).hexdigest()
  return json.dumps(q,sort_keys=True,ensure_ascii=False)
 links=soll.get('assets',[]);rechts=ist.get('assets',[])
 check(len(index(links))==len(links) and len(index(rechts))==len(rechts),'Doppelte Medienkennung')
 check(Counter(map(signatur,links))==Counter(map(signatur,rechts)),'Bild, Alt-Text oder Quellenangabe verändert')
 frei=set(index(rechts));zuordnung={};gruppen={}
 for bild in rechts:gruppen.setdefault(signatur(bild),[]).append(bild['id'])
 for r in links:
  k=r['id']
  kandidaten=[key for key in gruppen[signatur(r)] if key in frei]
  check(k in kandidaten or len(kandidaten)==1,'Medienzuordnung unklar')
  zuordnung[k]=k if k in kandidaten else kandidaten[0]
  frei.remove(zuordnung[k])
 def neu(o):
  if isinstance(o,list):return [neu(x) for x in o]
  if not isinstance(o,dict):return o
  q={k:neu(v) for k,v in o.items()}
  if isinstance(q.get('asset'),str):q['asset']=zuordnung[q['asset']]
  if q.get('shell')=='app' and isinstance(q.get('assets'),dict):
   q['assets']={k:zuordnung[v] if isinstance(v,str) else v for k,v in q['assets'].items()}
  return q
 def kern(p):return {k:v for k,v in p.items() if k not in ('assets','fragments')}
 identisch(kern(soll),kern(ist),'Kapitelreihenfolge, Glossar oder Paketkopf abweichend')
 a,b=soll['fragments'],ist['fragments']
 check(len(index(a))==len(a)==len(index(b))==len(b),'Andere Aufgabenzahl')
 ziel=index(b)
 for t in a:identisch(neu(t),ziel.get(t['id']),'Abweichung bei '+t['id'])
 return dict(medien=zuordnung,aufgaben=len(a),stufen=sum(1+len(t.get('stufen',[])) for t in a),gleicheSpeicherreihenfolge=list(index(a))==list(index(b)),gleicheLernreihenfolge=True)
