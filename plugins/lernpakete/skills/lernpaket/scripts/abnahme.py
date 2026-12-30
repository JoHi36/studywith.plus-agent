"""Gleicht abgeschlossene Versuche mit der unveränderten Paketdatei ab. Kein Upload."""
from pathlib import Path
import argparse, json, hashlib, sys, itertools
from pruefen import read

def review(src, folders):
    paket=read(src)
    fingerprint=hashlib.sha256(src.read_bytes()).hexdigest()
    sizes=[(w,z) for w in [320,390,1280] for z in ['dark','light']]
    needs=set()
    for f in paket['fragments']:
        for n,t in enumerate([f,f,f] if f.get('formula') else [f,*f.get('stufen',[])],1):
            kinds=['gut','erstes'] if t['shell']=='app' else ['gut','falsch']
            if t['shell']=='app' and len(t['inputs'])>1:
                kinds.extend(['feld'+str(i) for i in range(1,len(t['inputs'])-1)])
                kinds.append('letztes')
            for (w,th),k in itertools.product(sizes,kinds):
                needs.add((f['id'],n,w,th,k))
    formeln={t['id'] for t in paket['fragments'] if t.get('formula')}
    checked=set()
    failures=[]
    count=0
    for folder in folders:
        if not folder.is_dir():raise ValueError('Prüfordner fehlt')
        reports=list(folder.rglob('bericht.json'))
        for path in reports:
            d=read(path)
            if d.get('sha256')!=fingerprint:
                raise ValueError('Anderer Paketstand in '+str(path))
            if d.get('seitenfehler'):failures.append([str(path),'Seitenfehler'])
            width=d.get('breite') or d['abmessungen'][0]
            theme=d.get('schema') or d['thema']
            for row in d['versuche']:
                count+=1
                mode=d.get('modus') or ('gut' if row['richtig'] else 'falsch')
                key=(row['id'],row['stufe'],width,theme,mode)
                if row['id'] in formeln and not (d.get('vergleich') and row.get('zahlen') and 'ergebnis' in row and row.get('modusFormel') in ['Stellen','Ergebnis']):
                    failures.append([key,'Unabhängige Vergleichsrechnung fehlt'])
                    continue
                if row.get('ok') is True:checked.add(key)
                else:failures.append([key,row.get('fehler','ohne Freigabe')])
    fields=sorted(needs-checked)
    extra=[]
    for f in paket['fragments']:
        if f.get('ladder') or f.get('formula') and any(v[0]==f['id'] for v in fields):
            extra.append(f['id'])
    return {'sha256':fingerprint,'protokollierteVersuche':count,'erwarteteVersuche':len(needs),'erfolgreich':len(needs&checked),
            'fehler':failures,'fehlen':fields,'separatPruefen':extra,
            'vollstaendigFuerExpliziteStufen':not fields and not failures and len(needs)>0,
            'grenze':'Die drei Formellernstufen werden mit den gezogenen Werten geprüft. Nicht jede mögliche Kombination wird im Player ausgeführt. Quellen und optische Qualität separat prüfen.'}

if __name__=='__main__':
    a=argparse.ArgumentParser()
    a.add_argument('paket',type=Path);a.add_argument('ordner',type=Path,nargs='+')
    opts=a.parse_args()
    res=review(opts.paket,opts.ordner)
    print(json.dumps(res,ensure_ascii=False,indent=2))
    if not res['vollstaendigFuerExpliziteStufen'] or res['separatPruefen']:sys.exit(1)
