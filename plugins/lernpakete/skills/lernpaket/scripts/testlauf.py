"""Lokale, endliche Abnahme einer unveränderlichen Arbeitskopie im offiziellen Player."""
import subprocess,json,itertools,concurrent.futures,hashlib,time,sys,os
from pathlib import Path
import argparse
arg=argparse.ArgumentParser(description='Automatisierte Bedienversuche an einem vollständig gebauten Lernpaket')
arg.add_argument('paket',type=Path);arg.add_argument('vorlage',type=Path);arg.add_argument('ausgabe',type=Path)
arg.add_argument('--vorher',type=Path,help='Nur die frühe schmale Sichtung fester Formen auf Änderungen seit dieser Fassung konzentrieren. Der vollständige Test folgt in jedem Fall.')
arg.add_argument('--rechnung',type=Path);arg.add_argument('--parallel',type=int,choices=[1,2,3,4],default=2)
arg.add_argument('--linien',nargs='*',default=[],help='Kennungen von SVG-Grafiken mit Messkurven für die Kontrastprobe')
arg.add_argument('--fehlprobe',type=Path,help='Optional kompletter Vorlauf von fehlversuch.py am selben Paket und Player. Ohne Angabe startet er hier zuerst.')
arg.add_argument('--fortsetzen',type=Path,help='Eigener unterbrochener Lauf. Nur vollständige Bedienreihen mit passendem Nachweis in einen neuen Zielordner übernehmen.')
arg.add_argument('--modellbilder',action='store_true',help='Im Hauptlauf reguläre Modellbilder bei 390 px in beiden Schemata und 320 px dunkel speichern. Bedienungen, Fehlerbilder und Vorprüfungen in vollem Umfang.')
arg.add_argument('--bildauswahl',action='store_true',help='Bei festen Formen reguläre Vorher- und Lösungsbilder nur bei 390 px dunkel aufheben. Alle Bedienungen, Breiten, Farbschemata, Apps und Fehlerbilder bleiben erhalten.')
a=arg.parse_args();src,root,probe=a.paket,a.ausgabe,a.rechnung
if a.fortsetzen is not None:
 alt=a.fortsetzen
 if (not alt.is_dir() or alt.is_symlink() or root.resolve().is_relative_to(alt.resolve())
     or alt.resolve().is_relative_to(root.resolve())):arg.error('Getrennte lokale Prüfpfade wählen.')
if not a.vorlage.is_file() or a.vorlage.read_text().count('id="paket">null')!=1:arg.error('Lokale, leere SWP-Prüfvorlage verwenden.')
if root.exists() and (not root.is_dir() or any(root.iterdir())):arg.error('Einen neuen Ausgabeordner angeben.')
vorlage=hashlib.sha256(a.vorlage.read_bytes()).hexdigest()
def vorlage_pruefen():
 if hashlib.sha256(a.vorlage.read_bytes()).hexdigest()!=vorlage:raise ValueError('Playerdatei während des Tests geändert.')
sha=hashlib.sha256(src.read_bytes()).hexdigest();p=json.loads(src.read_text(encoding='utf-8-sig'));tasks=p['fragments']
fixed=[g['id'] for g in tasks if g['shell']!='app' and not g.get('formula')]
apps=[g['id'] for g in tasks if g['shell']=='app']
formula=[g['id'] for g in tasks if g.get('formula')]
if any(g.get('ladder') for g in tasks):arg.error('Automatische Stufen separat spielen. Vollständige Abnahme noch offen.')
if formula and (not probe or not probe.is_file()):arg.error('Für jede Formel eine unabhängige Vergleichsrechnung mit --rechnung angeben.')
if not tasks:arg.error('Leeres Paket')
if len({t['id'] for t in tasks})!=len(tasks):arg.error('Doppelte Aufgabenkennung')
if any(t['shell']=='app' and (len(t.get('stufen',[]))!=2 or any(k.get('shell')!='app' for k in t.get('stufen',[]))) for t in tasks):arg.error('Unvollständige Modellstufen')
base=Path(__file__).resolve().parent
from teilbeleg import werkzeuge,uebernehmen,schliessen
def vergleich():
 return hashlib.sha256(probe.read_bytes()).hexdigest()if formula else None
stempel=werkzeuge()
kontext={'paket':sha,'vorlage':vorlage,'rechnung':vergleich(),'werkzeuge':stempel}
if a.bildauswahl:kontext['bildauswahl']='fest-390-dark'
uebernommen=[]
units=[]
if fixed:units.append(('fest','grundformen',fixed))
if apps:units.append(('apparat','player',apps))
if formula:units.append(('rechnen','formeln',[]))
root.mkdir(parents=True,exist_ok=True)
if fixed:
 from grundblick import messen,sicher
 print('Frühe Sichtung fester Formen bei 320 Pixeln',flush=True)
 sicht=messen(src,a.vorlage,root/'Grundblick',a.vorher)
 if sicht['sha256']!=sha:raise ValueError('Abweichender Paketstand in der Sichtung')
 sicher(sicht)
 print('Schmale Ansicht bestätigt',sicht['untersucht'],flush=True)
if a.linien or any(t['type']=='image/svg+xml' for t in p.get('assets',[])):
 from farbprobe import pruefe
 farben=pruefe(src,a.vorlage,a.linien)
 if farben['sha256']!=sha:raise ValueError('Die Aufnahme hat eine abweichende Fassung.')
 (root/'Farbprobe.json').write_text(json.dumps(farben,ensure_ascii=False,indent=2))
 print('Offene SVG-Flächen, Sichtprüfung der Treffer in Farbprobe.json', {k:len(v['pruefen']) for k,v in farben['ansichten'].items()},flush=True)
 if 'bildrand' in farben:
  rand=farben['bildrand']
  print('SVG-Beschriftungen, Randbefunde und manuelle Prüfungen',rand['gemessen'],len(rand['pruefen']),len(rand['manuell']),flush=True)
if apps:
 from fehlversuch import lauf,bestaetigen
 vorher=a.fehlprobe if a.fehlprobe else root.with_name(root.name+'-Fehlprobe')
 if not a.fehlprobe:
  print('Zuerst falsche und gemischte Antworten bei 320 Pixeln',flush=True)
  stand=lauf(src,a.vorlage,vorher,fruehstopp=True)
  if stand['fehler']:raise SystemExit('Vor der Gesamtprüfung die Befunde in '+str(vorher/'fehlversuch.json')+' bearbeiten.')
 evidence=bestaetigen(src,a.vorlage,vorher)
 (root/'Vorab.json').write_text(json.dumps(evidence,ensure_ascii=False,indent=2))
 print('Frühe Fehlerprüfung bestätigt',evidence['versuche'],flush=True)
 # Früh abfangen, wenn in einer breiten Zeichenfläche nur der Randabstand in CSS-Pixeln fest bleibt.
 if hashlib.sha256(src.read_bytes()).hexdigest()!=sha:raise ValueError('Paket vor der Großansicht geändert.')
 gross=root.with_name(root.name+'-Gross')
 if gross.exists():raise ValueError('Für die Großansicht einen unbenutzten Ausgabeordner wählen.')
 print('Großansicht jeder Modellstufe vor der Gesamtprüfung',flush=True)
 status=subprocess.run([sys.executable,str(base/'auftraege.py'),str(src),str(a.vorlage),str(gross),'--breite','1280','--thema','dark','--ids',*apps])
 if status.returncode:raise SystemExit('Hinweise in '+str(gross)+' klären, dann neu starten.')
 desktop=json.loads((gross/'sicht.json').read_text())
 soll={id+'-'+str(n) for id in apps for n in (1,2,3)}
 if (desktop.get('sha256')!=sha or desktop.get('breite')!=1280 or desktop.get('schema')!='dark'
    or desktop.get('untersucht')!=len(soll) or set(desktop.get('schrift',{}))!=soll
    or desktop.get('hinweise')!=[] or desktop.get('seitenfehler')!=[]
    or any(d.get('fehler')!=[] for d in desktop['schrift'].values())):
  raise SystemExit('Die Großansicht ist nicht vollständig belegt.')
 (root/'Desktop.json').write_text(json.dumps(desktop,ensure_ascii=False,indent=2))
 print('Frühe Großansicht bestätigt',len(soll),flush=True)
def run(item):
 w,theme,(group,script,ids)=item
 vorlage_pruefen()
 if hashlib.sha256(src.read_bytes()).hexdigest()!=sha:raise ValueError('Paket geändert.')
 name=group+'-'+str(w)+'-'+theme
 if uebernehmen(a.fortsetzen,root,kontext,p,w,theme,group):
  uebernommen.append(name)
  print('Vollständig übernommen',name,flush=True)
  return 0
 args=[sys.executable,str(base/(script+'.py')),str(src),str(a.vorlage)]
 if group=='rechnen':args.append(str(probe))
 args+=[str(root/group),'--breite',str(w),'--thema',theme]
 if group=='apparat' and a.modellbilder:args.append('--modellbilder')
 if group=='fest' and a.bildauswahl:args.append('--bildauswahl')
 if ids:args+=['--ids',*ids]
 start=time.time()
 print('Beginn',name,flush=True)
 with open(root/(name+'.log'),'w') as stream:
  proc=subprocess.run(args,stdout=stream,stderr=subprocess.STDOUT,env={**os.environ,'PYTHONUNBUFFERED':'1'})
 if not proc.returncode:
  vorlage_pruefen()
  if hashlib.sha256(src.read_bytes()).hexdigest()!=sha or vergleich()!=kontext['rechnung']:raise ValueError('Prüfdaten während des Laufs geändert.')
  schliessen(root,kontext,p,w,theme,group)
 print('Ergebnis',name,proc.returncode,round(time.time()-start),flush=True)
 return proc.returncode
cases=list(itertools.product([320,390,1280],['dark','light'],units))
cases.sort(key=lambda t:(0 if t[0]==320 else 1 if t[0]==390 else 2,0 if t[2][0]=='fest' else 1,t[1],t[2][0]))
with concurrent.futures.ThreadPoolExecutor(max_workers=a.parallel) as threads:
 failures=sum(r!=0 for r in threads.map(run,cases))
if hashlib.sha256(src.read_bytes()).hexdigest()!=sha:raise ValueError('Paket im Lauf geändert.')
if vergleich()!=kontext['rechnung'] or werkzeuge()!=stempel:raise ValueError('Prüfwerkzeuge oder Kontrollrechnung während des Laufs geändert.')
if a.fortsetzen is not None:
 (root/'Fortsetzung.json').write_text(json.dumps(dict(kontext=kontext,uebernommen=sorted(uebernommen),neu=sorted(group+'-'+str(w)+'-'+theme for w,theme,(group,_,_) in cases if group+'-'+str(w)+'-'+theme not in uebernommen)),ensure_ascii=False,indent=2))
with open(root/'zusammen.json','w') as out:
 k=subprocess.run([sys.executable,str(base/'abnahme.py'),str(src),str(root)],stdout=out)
vorlage_pruefen()
if not failures and not k.returncode:
 from protokolle import nachweis
 nachweis(src,root,vorlage)
print('Abschluss',sha,failures,k.returncode,flush=True)
sys.exit(1 if failures or k.returncode else 0)
