"""Den kürzesten sinnvollen Zwischentest bestimmen. Nie Prüfbelege übernehmen."""
import argparse,hashlib,json
from pathlib import Path
from pruefen import validate,read
def index(seq):return {x['id']:x for x in seq}
def kapitel(p):
    z={}
    def durch(sections,path=()):
        for c in sections:
            hand=path+({k:v for k,v in c.items() if k not in ('fragments','sections')},)
            for i in c.get('fragments',[]):z[i]=hand
            durch(c.get('sections',[]),hand)
    durch(p.get('sections',[]))
    return z
def abhaengig(obj,ids):
    """Erfasst auch Zuordnungen in den Modellen und Aufgaben der weiteren Stufen."""
    refs=set();extern=False
    def visit(o,aufgabe=False):
        nonlocal extern
        if isinstance(o,list):
            for x in o:visit(x)
        elif isinstance(o,dict):
            if isinstance(o.get('medium'),str):extern=True
            for k,v in o.items():
                # Die eigene Kennung einer Aufgabe ist keine Bildreferenz, auch wenn ein anderes Kapitel ein gleichnamiges Bild enthält.
                if aufgabe and k=='id' and 'shell' in o and 'title' in o:continue
                visit(v)
        elif isinstance(o,str) and o in ids:refs.add(o)
    if isinstance(obj,list):
        for f in obj:visit(f,True)
    else:visit(obj,True)
    return refs,extern
def unterschied(alt,neu):
    validate(alt);validate(neu)
    if alt['id']!=neu['id']:raise ValueError('Nur Revisionen derselben Paketkennung vergleichen.')
    a,b=index(alt['fragments']),index(neu['fragments'])
    k0,k1=kapitel(alt),kapitel(neu)
    m0,m1=[index(p.get('assets',[])) for p in (alt,neu)]
    media={i for i in m0.keys()|m1.keys() if m0.get(i)!=m1.get(i)}
    anders={k for k in alt.keys()|neu.keys() if k not in ('fragments','assets','sections') and alt.get(k)!=neu.get(k)}
    why={}
    def add(i,grund):
        if i in b and grund not in why.get(i,[]):why.setdefault(i,[]).append(grund)
    zugeordnet=set()
    for i,f in b.items():
        if i not in a:add(i,'neu')
        elif a[i]!=f:add(i,'Inhalt')
        if k0.get(i)!=k1.get(i):add(i,'Kapitel')
        refs,extern=abhaengig(f,m1.keys())
        zugeordnet|=refs
        if extern:add(i,'externe Medienfassung gesondert vergleichen')
        if refs&media:add(i,'Medium')
    for f in a.values():zugeordnet|=abhaengig(f,m0.keys())[0]
    def reihe(p):
        s=list(kapitel(p))
        return s or list(index(p['fragments']))
    def daneben(s):
        return {i:(None if n==0 else s[n-1],s[n+1] if n+1<len(s) else None) for n,i in enumerate(s)}
    for left,right in [(reihe(alt),reihe(neu)),(list(a),list(b))]:
        vor=daneben(left);nach=daneben(right)
        for i in b:
            if vor.get(i)!=nach[i]:add(i,'Übergang')
    if anders or media-zugeordnet:
        for i in b:add(i,'Paketdaten oder unklare Medienzuordnung')
    probe={k:[] for k in ('fest','modell','formel')}
    for i,t in b.items():
        if i in why:probe['modell' if t['shell']=='app' else 'formel' if t.get('formula') else 'fest'].append(i)
    return dict(paket=neu['id'],anzahl=len(b),nurZwischentest=True,freigabe=False,hinweis='Für die Auslieferung das Ergebnis gegen die endgültige Datei abgleichen. Reine Ergänzungen und einzelne Ersetzungen zusätzlich mit bestand.py belegen. Bei geänderten Werkzeugen, Quellen oder Playern die betroffenen Prüfungen unabhängig von dieser Liste durchführen.',pruefen=probe,gruende=why,entfernt=sorted(a.keys()-b.keys()),felder=sorted(anders),medien=sorted(media),unklar=sorted(media-zugeordnet))
def plan(von,nach):
    status=unterschied(read(von),read(nach))
    for k,f in [('vorher',von),('jetzt',nach)]:status[k]=hashlib.sha256(Path(f).read_bytes()).hexdigest()
    return status
if __name__=='__main__':
    arg=argparse.ArgumentParser(description=__doc__)
    arg.add_argument('vorher',type=Path);arg.add_argument('jetzt',type=Path)
    p=arg.parse_args();d=plan(p.vorher,p.jetzt)
    print(json.dumps(d,ensure_ascii=False,indent=2))
    if d['entfernt']:raise SystemExit('Entfernte Aufgaben erst klären.')
