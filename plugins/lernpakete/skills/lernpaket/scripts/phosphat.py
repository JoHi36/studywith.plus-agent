"""P-O-Bindungsarten am validierten Skelett. Nur Konnektivität, keine ΔG-Prognose."""
from geruest import zeichnen
from messband import fordere

def phosphatorte(orte,bindungen,*,hoehe=208,ladungen=None,oxo=None):
    """Je Phosphor ein Eintrag mit den beteiligten Atomindizes. P-O-P wird einmal gespeichert."""
    zeichnen('phosphat-test','Phosphatderivat mit geprüftem Bindungsgraphen.',orte,bindungen,hoehe=hoehe,ladungen=ladungen,oxo=oxo)
    art=[v[0]for v in orte]
    a=[{}for _ in orte]
    for i,j,w in bindungen:
        a[i][j]=a[j][i]=w
    lad=dict(ladungen or [])
    p=[i for i,t in enumerate(art)if t=='P']
    fordere(bool(p),'Das Gerüst enthält kein Phosphat.')
    links=[];stellen=[]
    for i in p:
        s={k:[]for k in ('ester','cc_doppel','acyl','bruecke','oh','anion','oxo')}
        for j in sorted(a[i]):
            nach=sorted(u for u in a[j]if u!=i)
            if not nach:
                s['oxo' if a[i][j]==2 else 'anion' if lad.get(j)==-1 else 'oh'].append(j)
                continue
            u,=nach
            if art[u]=='P':
                s['bruecke'].append([j,u])
                if i<u:links.append([i,j,u])
                continue
            fordere(art[u]=='C','Nur O–C oder O–P als Brücken.')
            mehrfach=[art[z]for z,w in a[u].items()if w>1]
            fordere(not mehrfach or mehrfach in (['O'],['C']) and 3 not in a[u].values(),'Mehrfachbindung am Esterzentrum nicht unterstützt.')
            if mehrfach==['O']:s['acyl'].append([j,u])
            else:
                s['ester'].append([j,u])
                if mehrfach==['C']:s['cc_doppel'].append([j,u])
        stellen.append(dict(p=i,**s))
    return dict(stellen=stellen,pop=sorted(links))
