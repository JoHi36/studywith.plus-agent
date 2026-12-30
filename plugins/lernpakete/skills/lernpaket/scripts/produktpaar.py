"""Vergleicht eine beobachtete Produktanzeige mit separat benannten Graphkomponenten."""
from trennung import trennung

def produktpaar(anzahl,bindungen,anker,schnitt,namen,beobachtet):
    """Der Anker benennt die festgehaltene Seite. Namen sind Tupel von Knoten-IDs aufsteigend zugeordnet.
    Beobachtet werden (Indizes der getrennten Seite, Text der Ankerseite, Text der getrennten Seite).
    Ohne Schnitt ist der Text der abgetrennten Seite leer. Erfasst werden die sichtbaren Bezeichnungen
    des geprüften Modells, keine vom Prüfer aus der Lösung nachträglich erzeugten Ersatzwerte.
    """
    if type(anzahl)!=int or not 2<=anzahl<=2048:raise ValueError('Knotenzahl')
    def ok(i):return type(i)==int and 0<=i<anzahl
    if not ok(anker):raise ValueError('Anker')
    if type(namen)!=dict or not namen or len(namen)>2*anzahl+1:raise ValueError('Namensliste')
    def gruppe(k):
        return type(k)in(tuple,list)and 0<len(k)<=anzahl and all(ok(i)for i in k)and tuple(k)==tuple(sorted(set(k)))
    for k,n in namen.items():
        if not gruppe(k)or type(n)!=str or not n.strip()or len(n)>256:raise ValueError('Produktbezeichnung')
    if schnitt is None:
        # Für eine ungespaltene Struktur sind auch Ringe zulässig.
        if type(bindungen)not in (list,tuple)or not anzahl-1<=len(bindungen)<=4*anzahl:raise ValueError('Bindungszahl')
        adj=[set()for _ in range(anzahl)]
        for e in bindungen:
            if type(e)not in (list,tuple)or len(e)!=3:raise ValueError('Bindungsformat')
            i,j,z=e
            if not ok(i)or not ok(j)or i==j or j in adj[i]or type(z)!=int or z not in (1,2,3):raise ValueError('Bindung')
            adj[i].add(j)
            adj[j].add(i)
        seen={anker}
        q=[anker]
        while q:
            for j in adj[q.pop()]:
                if j not in seen:
                    seen.add(j)
                    q.append(j)
        if len(seen)!=anzahl:raise ValueError('Ausgangsstruktur nicht zusammenhängend')
        r,f=tuple(range(anzahl)),()
    else:
        if type(schnitt)not in (list,tuple)or len(schnitt)!=2:raise ValueError('Schnitt')
        l,u=trennung(anzahl,bindungen,*schnitt)
        r,f=(tuple(l),tuple(u))if anker in l else (tuple(u),tuple(l))
    if r not in namen or (f and f not in namen):raise ValueError('Name der Komponente fehlt')
    if type(beobachtet)not in(tuple,list)or len(beobachtet)!=3:raise ValueError('Messung')
    gruppeFrei,gebunden,frei=beobachtet
    if type(gruppeFrei)not in(tuple,list)or (gruppeFrei and not gruppe(gruppeFrei))or tuple(gruppeFrei)!=f:raise ValueError('Falsche Abtrennung')
    if type(gebunden)!=str or gebunden!=namen[r]:raise ValueError('Falscher Name auf Ankerseite')
    if type(frei)!=str or frei!=(namen[f]if f else ''):raise ValueError('Falscher Name auf abgetrennter Seite')
    return r,f
