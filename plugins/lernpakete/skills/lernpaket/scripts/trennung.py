"""Prüft die beiden Seiten einer Trennstelle im zusammenhängenden Molekülgraphen."""
def trennung(anzahl,bindungen,von,nach):
    if type(anzahl)!=int or not 2<=anzahl<=2048:
        raise ValueError('Atomzahl')
    def ok(i):return type(i)==int and 0<=i<anzahl
    if not ok(von) or not ok(nach) or von==nach:raise ValueError('Zielatome')
    if type(bindungen) not in (tuple,list) or not anzahl-1<=len(bindungen)<=4*anzahl:raise ValueError('Bindungszahl')
    adj=[set() for _ in range(anzahl)]
    for e in bindungen:
        if type(e) not in (list,tuple) or len(e)!=3:raise ValueError('Bindungsformat')
        i,j,z=e
        if not ok(i) or not ok(j) or i==j or j in adj[i] or type(z)!=int or z not in (1,2,3):
            raise ValueError('Bindung')
        adj[i].add(j)
        adj[j].add(i)
    if nach not in adj[von]:raise ValueError('Getrennte Atome sind nicht gebunden')
    adj[von].remove(nach)
    adj[nach].remove(von)
    def besuche(i):
        todo=[i]
        gefunden={i}
        while todo:
            for j in adj[todo.pop()]:
                if j not in gefunden:
                    gefunden.add(j)
                    todo.append(j)
        return sorted(gefunden)
    links,rechts=besuche(von),besuche(nach)
    if nach in links:raise ValueError('Ein einzelner Schnitt in einen Ring erzeugt keine zwei Fragmente')
    if len(links)+len(rechts)!=anzahl:raise ValueError('Die Ausgangsstruktur muss zusammenhängen')
    return links,rechts

def glykan(anzahl,bindungen):
    """Prüft gerichtete, azyklische α(1→4)/α(1→6)-Glucane. Jede Kante führt von der reduzierenden Seite nach außen."""
    if type(anzahl)!=int or not 1<=anzahl<=2048:raise ValueError('Restzahl')
    if type(bindungen)not in (tuple,list)or len(bindungen)>=anzahl:raise ValueError('Bindungszahl')
    def ok(i):return type(i)==int and 0<=i<anzahl
    vorgaenger=[None]*anzahl
    nachfolger=[{}for _ in range(anzahl)]
    for k in bindungen:
        if type(k)not in(tuple,list)or len(k)!=3:raise ValueError('Bindungsformat')
        i,j,z=k
        if not ok(i)or not ok(j)or i==j or type(z)!=int or z not in(4,6):raise ValueError('Unzulässige Glucanbindung')
        if z in nachfolger[i]or vorgaenger[j]!=None:raise ValueError('Sauerstoffposition oder anomeres Zentrum doppelt belegt')
        vorgaenger[j]=i
        nachfolger[i][z]=j
    wurzeln=[i for i,v in enumerate(vorgaenger)if v is None]
    zweige=[i for i,n in enumerate(nachfolger)if len(n)==2]
    enden=[i for i,n in enumerate(nachfolger)if not n]
    erreicht=set()
    groessen=[]
    for i in wurzeln:
        vor=len(erreicht)
        offen=[i]
        while offen:
            k=offen.pop()
            if k in erreicht:raise ValueError('Kreis')
            erreicht.add(k)
            offen.extend(nachfolger[k].values())
        groessen.append(len(erreicht)-vor)
    if len(erreicht)!=anzahl:raise ValueError('Ringförmiger Teil')
    return dict(wurzeln=wurzeln,groessen=groessen,enden=enden,gabeln=zweige,
                vier=sum(4 in n for n in nachfolger),sechs=sum(6 in n for n in nachfolger))
