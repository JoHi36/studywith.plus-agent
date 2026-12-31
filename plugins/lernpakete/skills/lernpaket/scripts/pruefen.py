"""Private lokale Prüfung nativer SWP-Dateien. Verändert niemals ein Serverpaket."""
import argparse,base64,hashlib,json,sys
from collections import Counter
from pathlib import Path
import xml.etree.ElementTree as ET

def require(test,reason):
    if not test:raise ValueError(reason)
def read(path):
    d=json.loads(Path(path).read_text(encoding='utf-8-sig'))
    if 'jsonrpc' in d:
        require('result' in d and not d['result'].get('isError'),'Serverfehler')
        d=json.loads(d['result']['content'][0]['text'])
    return d
def unique(items,label):
    ids=[x['id'] for x in items]
    require(all(ids) and len(ids)==len(set(ids)),label+'-IDs fehlen oder wiederholen sich')
    return ids
def tree(sections,depth=1):
    require(depth<=2,'Nur Kapitel und eine Ebene von Unterkapiteln zulässig')
    require(isinstance(sections,list) and sections,'Leere oder ungültige Kapitelliste')
    for c in sections:
        require(isinstance(c,dict) and set(c)<={'id','title','fragments','sections'},'Ungültige Kapitelstruktur')
        require(all(isinstance(c.get(k),str) and c[k].strip() for k in ('id','title')) and '::' not in c['title'],'Kapitel-ID oder Titel ungültig')
        require(isinstance(c.get('fragments'),list) and all(isinstance(k,str) for k in c['fragments']),c['id']+' braucht eine Liste fragments, ggf. []')
        yield c
        if 'sections' in c:yield from tree(c['sections'],depth+1)
def validate(p):
    require(p.get('format')=='plus' and p.get('version')==2,'Erwartet .plus v2')
    require(p.get('id') and p.get('title'),'Paketkennung oder Titel fehlt')
    tasks=p['fragments']
    ids=unique(tasks,'Aufgaben')
    chapters=list(tree(p['sections'])) if 'sections' in p else []
    unique(chapters,'Kapitel')
    require(ids and (not chapters or Counter(ids)==Counter(k for c in chapters for k in c.get('fragments',[]))),'Kapitelzuordnung ist unvollständig oder doppelt')
    assets=p.get('assets',[])
    keys=unique(assets,'Medien')
    for a in assets:
        b=base64.b64decode(a['data'],validate=True)
        require(b,a['id']+' ist leer')
        if a['type']=='image/svg+xml':
            root=ET.fromstring(b)
            require(root.tag.split('}')[-1]=='svg','SVG erwartet')
            require(not any(el.tag.split('}')[-1] in ('script','foreignObject') for el in root.iter()),'Aktives SVG prüfen')
        if a['type'].startswith('image/'):require(a.get('alt') and a.get('credit'),'Bildnachweis oder Alternativtext fehlt bei '+a['id'])
    apps=0
    for t in tasks:
        fid=t['id']
        def used(o):
            if isinstance(o,dict):
                if isinstance(o.get('asset'),str):require(o['asset'] in keys,'Bild fehlt bei '+fid)
                if o.get('shell')=='app':
                    for v in o.get('assets',{}).values():
                        if isinstance(v,str):require(v in keys,'Modellbild fehlt bei '+fid)
                        else:require(isinstance(v,dict) and isinstance(v.get('medium'),str) and v['medium'],'Medienverweis fehlt bei '+fid)
                for v in o.values():used(v)
            elif isinstance(o,list):
                for v in o:used(v)
        used(t)
        if t.get('shell')!='app':continue
        apps+=1
        levels=[t,*t.get('stufen',[])]
        require(len(levels)==3 and len(set(v['question'] for v in levels))==3,'Drei eigenständige Stufen fehlen bei '+fid)
        for level in levels:
            require(level['shell']=='app' and level.get('inputs') and level.get('solution') and level.get('app') and not level.get('ladder'),'Unvollständige Mini-App '+fid)
            unique(level['inputs'],fid+' Eingabe')
            for x in level['inputs']:
                if x['kind']=='number' and 'expected' in x:
                    v=x['expected']
                    require(x['min']<=v<=x['max'] and x.get('start')!=v,'Ziel unerreichbar oder vorgegeben bei '+fid)
                    if 'step' in x:
                        pos=(v-x['min'])/x['step']
                        require(abs(pos-round(pos))<1e-6,'Schrittweite passt nicht bei '+fid)
                if x['kind'] in ('choice','choices') and 'expected' in x:
                    vs=x['expected'] if isinstance(x['expected'],list) else [x['expected']]
                    require(all(v in x['options'] for v in vs),'Auswahl fehlt bei '+fid)
    return dict(titel=p['title'],fachkapitel=len(p.get('sections',[])) or 1,aufgaben=len(ids),miniApps=apps,medien=len(keys))
def normalize(p):
    # Ein leeres Medienfeld kann im Readback fehlen. Nur das optionale Feld am Paket ergänzen.
    if 'assets' not in p:p['assets']=[]
    require(type(p['assets'])==list,'Medienverzeichnis muss eine Liste sein')
    images={}
    for a in p.get('assets',[]):
        key=hashlib.sha256(json.dumps({k:v for k,v in a.items() if k!='id'},sort_keys=True,ensure_ascii=False).encode()).hexdigest()
        images[a['id']]=key
        a['id']=key
    def resolve(x):
        if isinstance(x,dict):
            if isinstance(x.get('asset'),str) and x['asset'] in images:x['asset']=images[x['asset']]
            if x.get('shell')=='app' and isinstance(x.get('assets'),dict):
                for k,v in x['assets'].items():
                    if isinstance(v,str) and v in images:x['assets'][k]=images[v]
            for v in x.values():resolve(v)
        elif isinstance(x,list):
            for v in x:resolve(v)
    resolve(p['fragments'])
    if p.get('sections'):p['fragments'].sort(key=lambda row:row['id'])
    p.get('assets',[]).sort(key=lambda x:(x['id'],x.get('alt','')))
    return p
def verify(p,u,r,public):
    require(u.get('hochgeladen') and u.get('packageId') and u['packageId']==r['packageId'],'Paket-ID oder Uploadbestätigung fehlt')
    require(u.get('versionId') and u['versionId']==r['versionId'],'Versionskonflikt')
    require(u.get('fragmente')==len(p['fragments']),'Aufgabenzahl der Übertragung abweichend')
    q=r['paket']
    validate(q)
    a,b=normalize(p),normalize(q)
    if a!=b:raise ValueError('Abweichung in '+', '.join(k for k in set(a)|set(b) if a.get(k)!=b.get(k)))
    return dict(packageId=u['packageId'],versionId=u['versionId'],rueckvergleich=True,oeffentlich_gelistet=any(x['packageId']==u['packageId'] for x in public['packages']))
def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('modus',choices=['lokal','player','vergleich'])
    parser.add_argument('paket',type=Path)
    parser.add_argument('dateien',nargs='*',type=Path)
    a=parser.parse_args()
    require(len(a.dateien)==dict(lokal=0,player=2,vergleich=3)[a.modus],'Anzahl der Dateien prüfen. Beispiele in SKILL.md.')
    p=read(a.paket);out=validate(p)
    if a.modus=='vergleich':out.update(verify(p,*map(read,a.dateien)))
    if a.modus=='player':
        src,dest=a.dateien
        template=src.read_text(encoding='utf-8')
        marker='id="paket">null</script>'
        require(template.count(marker)==1,'Prüfvorlage hat sich geändert')
        data=json.dumps(p,ensure_ascii=False).replace('<',r'\u003c')
        with dest.open('x',encoding='utf-8') as f:f.write(template.replace(marker,'id="paket">'+data+'</script>'))
        require(json.loads(dest.read_text(encoding='utf-8').split('id="paket">')[-1].split('</script>')[0])==p,'Kontrolle des eingebetteten Pakets fehlgeschlagen')
    print(json.dumps(out,ensure_ascii=False))
if __name__=='__main__':
    try:main()
    except (ValueError,KeyError,IndexError,TypeError,OSError,ET.ParseError) as e:
        sys.exit('Prüfung abgebrochen. '+str(e)[:190])
