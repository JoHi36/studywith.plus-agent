"""Vor dem langen Lauf die native Rückmeldung auch bei langer und gemischter Ausgabe spielen."""
from pathlib import Path
import math,sys,hashlib,json,shutil,argparse
from pruefen import read

def planen(p,ids=None,mehrfach=False):
    modelle=[f for f in p['fragments'] if f.get('shell')=='app' and (not ids or f['id'] in ids)]
    wenn={x['id'] for x in modelle}
    if ids and (set(ids)!=wenn or len(ids)!=len(wenn)):raise ValueError('Kennungen doppelt, unbekannt oder keine Mini-App')
    if not modelle or len(wenn)!=len(modelle):raise ValueError('Keine eindeutigen Mini-Apps')
    risiken={}
    for f in modelle:
        stufen=[f,*f.get('stufen',[])]
        if len(stufen)!=3 or any(s.get('shell')!='app' for s in stufen):raise ValueError('Drei ausdrückliche Modellstufen erforderlich')
        for n,s in enumerate(stufen,1):
            felder=s.get('inputs',[])
            if not felder or len(set(i['id'] for i in felder))!=len(felder):raise ValueError('Eindeutige Regler erforderlich')
            if mehrfach and len(felder)==1:continue
            for i in felder:
                if i.get('kind')!='number' or not all(type(i.get(k)) in (int,float) and math.isfinite(i[k]) for k in ('min','max','expected')):raise ValueError('Eigene Bewertung oder andere Eingabeform separat mit dem Player prüfen')
                lo,hi,z,tol=i['min'],i['max'],i['expected'],i.get('tolerance',0)
                if not lo<=z<=hi or not 0<=tol<max(abs(hi-z),abs(lo-z)):raise ValueError('Kein eindeutiger Falschwert')
            # Der erste Durchgang erzeugt gleichzeitig die langen Rückmeldungen aller Felder.
            arten=['einzeln'] if len(felder)==1 else ['daneben','erstes','letztes',*['feld'+str(j) for j in range(1,len(felder)-1)]]
            for art in arten:risiken.setdefault(art,[]).append((f['id'],n))
    if not risiken:raise ValueError('Keine Stufe für diese Auswahl')
    return {k:risiken[k] for k in ('daneben','letztes','erstes',*sorted(k for k in risiken if k.startswith('feld')),'einzeln') if k in risiken}

def lauf(pfad,vorlage,dest,ids=None,mehrfach=False,hell=False,fruehstopp=False):
    from player import shortview,run
    from playwright.sync_api import sync_playwright
    digest=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
    sha=digest(pfad);rahmen=digest(vorlage);p=read(pfad);plan=planen(p,ids,mehrfach)
    if dest.exists() and (not dest.is_dir() or any(dest.iterdir())):raise ValueError('Neuen Ordner angeben')
    tmpl=vorlage.read_text()
    if tmpl.count('id="paket">null')!=1:raise ValueError('Leere offizielle Prüfseite verwenden')
    dest.mkdir(exist_ok=True,parents=True)
    thema='light' if hell else 'dark'
    r=dict(sha256=sha,vorlage=rahmen,breite=320,hoehe=620,thema=thema,plan=plan,erwartet=sum(map(len,plan.values())),fehler=[],versuche=0,freigabe=False,hinweis='Nur früher Bildschirmtest. Die komplette Abnahme mit Sichtkontrolle bleibt erforderlich.')
    def sichern():
        (dest/'fehlversuch.json').write_text(json.dumps(r,ensure_ascii=False,indent=2))
    sichern()
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path=shutil.which('chromium'),args=['--enable-unsafe-swiftshader'])
        for modus,faelle in plan.items():
            if sha!=digest(pfad) or rahmen!=digest(vorlage):raise ValueError('Arbeitsstand verändert')
            block=shortview(p,list(dict.fromkeys(x[0] for x in faelle)))
            # Gemischte Durchgänge betreffen ausschließlich die Mehrfeldstufen.
            art='multierstes' if modus=='erstes' else modus
            n=run(browser,tmpl,block,sha,dest,320,620,thema,art)
            data=json.loads((dest/('320-'+thema+'-'+art)/'bericht.json').read_bytes())
            l=data['versuche']
            if data['sha256']!=sha or data['modus']!=art or sorted((z['id'],z['stufe']) for z in l)!=sorted(faelle) or n!=sum(not z['ok'] for z in l):
                raise ValueError('Fehlende oder fremde Messung')
            r['fehler']+= [[z['id'],z['stufe'],modus,z.get('fehler','')] for z in l if not z['ok']]
            r['versuche']+=len(l);sichern()
            if n and fruehstopp:
                r['abgeschlossen']=False
                r['abbruch']=dict(modus=modus,wegen='Fehler im ersten betroffenen Testblock',ausstehend=r['erwartet']-r['versuche'])
                sichern()
                break
        browser.close()
    if sha!=digest(pfad) or rahmen!=digest(vorlage):raise ValueError('Dateistand verändert')
    if r.get('abbruch'):return r
    if r['versuche']!=r['erwartet']:raise ValueError('Unvollständige Prüfung')
    r['abgeschlossen']=True;sichern()
    return r
def bestaetigen(paket,vorlage,ordner):
    """Erst weitergehen, wenn die einzelnen Spielversuche zum vollständigen Band und Player passen."""
    def fordere(trifft,info):
        if not trifft:raise ValueError(info)
    roh=read(paket);plan=planen(roh)
    p={(x['id'],i):s for x in roh['fragments'] if x.get('shell')=='app' for i,s in enumerate([x,*x.get('stufen',[])],1)}
    sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
    daten=json.loads((ordner/'fehlversuch.json').read_bytes())
    n=sum(map(len,plan.values()))
    fordere(daten.get('sha256')==sha(paket) and daten.get('vorlage')==sha(vorlage),'Dateistand oder Player abweichend')
    fordere('abbruch' not in daten and daten.get('abgeschlossen') is True and daten.get('fehler')==[] and daten.get('versuche')==daten.get('erwartet')==n,'Unvollständiger oder nicht bestandener Vorlauf')
    fordere(daten['plan']==json.loads(json.dumps(plan)),'Auswahl deckt den Band nicht ab')
    thema=daten['thema'];fordere(thema in ('dark','light') and daten['breite']==320 and daten['hoehe']==620,'Andere Abmessungen oder unbekanntes Schema')
    hashziel={}
    for modus,faelle in plan.items():
        art='multierstes' if modus=='erstes' else modus
        pfad=ordner/('320-'+thema+'-'+art)/'bericht.json'
        bericht=json.loads(pfad.read_bytes())
        fordere(bericht.get('sha256')==daten['sha256'] and bericht['abmessungen']==[320,620] and bericht['schema']==thema and bericht['modus']==art and not bericht.get('seitenfehler'),'Falscher Einzelbericht')
        zeilen=bericht['versuche']
        fordere(sorted((z['id'],z['stufe']) for z in zeilen)==sorted(faelle),'Lücken oder doppelte Versuche')
        for z in zeilen:
            s=p[(z['id'],z['stufe'])];regler=s['inputs'];anz=len(regler)
            fordere(z['ok'] is True and len(z['ergebnis'])==anz and len(z['nachher']['values'])==anz,'Prüfergebnis fehlt')
            fordere(z['start']['keys']==[x['id'] for x in regler] and set(z['beschriftung'])=={'start','eingriff','offen'} and all(not x['fehler'] for x in z['beschriftung'].values()),'Schrift oder Startzustand überprüfen')
            if s.get('play'):
                m=z['aufloesung'].get('bedienung',{})
                fordere(not m.get('fehler') and m.get('anzahl')==anz and len(m.get('punkte',[]))==9*anz,'Neun Prüfpunkte pro Eingabe nach dem Aufdecken erforderlich')
                for i in regler:
                    punkte={(int(x),int(y)) for k,x,y in m['punkte'] if k==i['id']}
                    fordere(len(punkte)==9,'Prüfpunkte nicht eindeutig')
            for j,(f,res,v) in enumerate(zip(regler,z['ergebnis'],z['nachher']['values'])):
                soll=f['expected']
                falsch=modus in ('einzeln','daneben') or modus=='erstes' and j==0 or modus=='letztes' and j==anz-1 or modus=='feld'+str(j)
                versuch=max((f['min'],f['max']),key=lambda r:abs(r-soll)) if falsch else soll
                fordere(abs(v-versuch)<1e-5 and abs(res['answered']-v)<1e-5 and abs(res['expected']-soll)<1e-5 and res['share']==(0 if falsch else 1),'Falsche Testeingabe oder unerwartete Wertung')
        hashziel[art]=sha(pfad)
    return dict(sha256=daten['sha256'],vorlage=daten['vorlage'],versuche=n,thema=thema,berichte=hashziel,freigabe=False)
if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('paket',type=Path);a.add_argument('vorlage',type=Path);a.add_argument('ausgabe',type=Path)
    a.add_argument('--ids',nargs='+');a.add_argument('--nur-mehrfach',action='store_true');a.add_argument('--hell',action='store_true')
    a.add_argument('--fruehstopp',action='store_true',help='Beim ersten fehlerhaften Block mit unvollständigem Bericht anhalten. Erfolgreiche Läufe bleiben vollständig.')
    x=a.parse_args();r=lauf(x.paket,x.vorlage,x.ausgabe,x.ids,x.nur_mehrfach,x.hell,x.fruehstopp)
    print(r['versuche'],'von',r['erwartet'],'Versuchen,',len(r['fehler']),'Befunde')
    sys.exit(1 if r['fehler'] else 0)
