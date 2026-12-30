"""Nur eindeutige H-tragende C-Zentren in einfachen offenen Molekülen mit vollständigem H-Besatz."""
from messband import fordere
import stereobild

_ordnung={'H':1,'C':6,'N':7,'O':8,'S':16}
_valenz={'H':1,'C':4,'N':3,'O':2,'S':2}

def rangfolge(elemente,bindungen,zentrum):
    """Erste zwei Schalen, kein Tie-Break bei Gleichheit. Erwartet eine bereits fachlich geprüfte Struktur."""
    fordere(type(elemente)==list and 5<=len(elemente)<=80 and all(type(e)==str and e in _ordnung for e in elemente),'Nur H, C, N, O und zweiwertiger S ohne Ladungen oder Isotope.')
    n=len(elemente)
    fordere(type(zentrum)==int and 0<=zentrum<n and elemente[zentrum]=='C','Ein zentrales C wählen.')
    fordere(type(bindungen)==list and len(bindungen)==n-1,'Genau ein offenkettiges Molekül wählen.')
    g=[{} for _ in range(n)]
    for b in bindungen:
        fordere(type(b) in (tuple,list) and len(b)==3 and all(type(v)==int for v in b),'Nur Atomindizes und ganzzahlige Bindungsordnung.')
        i,j,t=b
        fordere(0<=i<n and 0<=j<n and i!=j and j not in g[i] and t in (1,2,3),'Doppelte oder ungültige Bindung.')
        g[i][j]=g[j][i]=t
    seen={zentrum}
    for _ in range(n):
        neu=seen.union(*(g[i]for i in seen))
        if neu==seen:break
        seen=neu
    fordere(len(seen)==n and all(sum(d.values())==_valenz[e]for d,e in zip(g,elemente)),'Nur vollständig verbundene Moleküle mit allen H-Atomen und eindeutiger Valenz.')
    fordere(len(g[zentrum])==4 and sum(elemente[i]=='H'for i in g[zentrum])==1,'Das Zentrum muss drei Schweratomnachbarn und genau ein H haben.')
    def rang(i):
        stufe=sorted([_ordnung[elemente[k]]for k,t in g[i].items()if k!=zentrum for _ in range(t)],reverse=True)
        return [_ordnung[elemente[i]],*stufe,*([0]*(3-len(stufe)))]
    reihe=sorted(g[zentrum],key=rang,reverse=True)
    schalen=[rang(i)for i in reihe]
    fordere(len(set(tuple(s)for s in schalen))==4,'Gleichstand bis zur zweiten Schale. Weitere Rangregeln gesondert prüfen.')
    return dict(nachbarn=reihe,schalen=schalen)

def ansicht(q,zentrum,konfiguration,beschreibung):
    """Ausschließlich für den unveränderten Rückgabewert von pubchem.lesen nach stoffcheck.abgleich."""
    a=q['atome'];b=q['bindungen']
    t=rangfolge([v[0]for v in a],b,zentrum)
    ids=[i for i,v in enumerate(a)if v[0]!='H']
    fordere(q['schwer']==ids,'Schweratomreihenfolge stimmt nicht.')
    nr={i:j for j,i in enumerate(ids)}
    neu=dict(atome=[a[i]for i in ids],bindungen=[[nr[i],nr[j],t]for i,j,t in b if i in nr and j in nr],blick=None,beschreibung=beschreibung)
    f=t['nachbarn'];r=[nr[i]for i in f[:3]];h=a[f[-1]][1:]
    m=stereobild.ansicht(neu,[dict(zentrum=nr[zentrum],folge=r,h=h,lage=konfiguration)])
    return dict(stoff=m,zentrum=nr[zentrum],folge=r+[len(ids)],schalen=t['schalen'])
