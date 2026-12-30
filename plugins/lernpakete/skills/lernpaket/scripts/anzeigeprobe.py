"""Vergleicht nur die in der Aufgabe gefragten, sichtbaren Werte.
Die Abbildung wird unabhängig vom Szenencode festgelegt. Kein Lauf fremder Skripte.
"""
from fractions import Fraction
from itertools import product
from math import prod
from operator import lt,le,gt,ge
from unicodedata import normalize,category

def dezimal(wert,stellen):
    """Kaufmännisch auf eine feste Zahl von Stellen runden, ohne binäre Halbschritte."""
    if type(stellen)!=int or not 0<=stellen<=10:raise ValueError('Dezimalstellen von 0 bis 10 angeben')
    if isinstance(wert,bool)or not isinstance(wert,(Fraction,int,float)):raise ValueError('Zahl erwartet')
    x=Fraction(str(wert))
    v=abs(x)*10**stellen
    n=(2*v.numerator+v.denominator)//(2*v.denominator)
    s=str(n).zfill(stellen+1)
    return ('−' if x<0 and n else '')+(s[:-stellen]+','+s[-stellen:] if stellen else s)

def lesbar(s):
    if not isinstance(s,str)or len(s)>220:raise ValueError('Kurzen sichtbaren Text angeben')
    w=' '.join(normalize('NFC',s).split()).replace('−','-')
    if not w or any(category(c).startswith('C')for c in w):raise ValueError('Leerer oder unsichtbarer Text')
    return w

def gleichanzeige(stufe,sichtbar,*,richtung=None,limit=250000):
    """Alle gleich angezeigten Zielwerte auf unterschiedliche Wertung prüfen.
    sichtbar liefert eine Folge der erfragten Ausgaben als Text. Die optionale Richtung
    enthält (Feld, Vergleich, Grenze, wörtlicher Auftrag). Nur lokale, eigene Funktionen.
    """
    from modellprobe import werte,zahl
    felder=stufe['inputs']
    if (stufe.get('shell')!='app' or not callable(sichtbar) or not 1<=len(felder)<=16
        or type(limit)!=int or not 0<limit<=250000):raise ValueError('Direkt bewertete Modellstufe mit begrenztem Raster erwartet')
    ids=[f['id']for f in felder]
    if len(set(ids))!=len(ids):raise ValueError('Feldkennung doppelt')
    p=list(map(werte,felder));n=prod(a[2]for a in p)
    if n>limit:raise ValueError('Raster zu groß. Analytisch prüfen und relevante Bereiche getrennt belegen.')
    if richtung is not None:
        if not isinstance(richtung,(list,tuple))or len(richtung)!=4:raise ValueError('Feld, Vergleich, Grenze und wörtlichen Auftrag angeben')
        feld,op,wert,text=richtung
        vergleich={'<':lt,'<=':le,'>':gt,'>=':ge}
        if feld not in ids or op not in vergleich:raise ValueError('Ungültige Richtungsbedingung')
        grenze=zahl(wert);satz=lesbar(text)
        if len(satz)<6 or satz not in lesbar(stufe['question']):raise ValueError('Bedingung in der Frage nicht belegt')
        def erlaubt(a):return vergleich[op](a[feld],grenze)
    else:
        def erlaubt(a):return True
    def ansicht(a):
        s=sichtbar(dict(a))
        if not isinstance(s,(list,tuple))or not 1<=len(s)<=16:raise ValueError('Nur die gefragten Ausgaben als Liste von Texten liefern')
        return tuple(lesbar(i)for i in s)
    def gut(a):
        return all(abs(a[k]-v)<=t for k,(_,_,_,v,t) in zip(ids,p))
    def marke(a):
        return {k:str(v)for k,v in a.items()}
    treffer={};zeichen=0;konflikte=[];ausnahmen=[];schlecht=0;getrennt=0;z=0
    def raster():
        for indices in product(*(range(v[2])for v in p)):
            yield {k:l+s*i for k,(l,s,_,_,_),i in zip(ids,p,indices)}
    for a in raster():
        if gut(a):
            if not erlaubt(a):raise ValueError('Wertung akzeptiert eine Eingabe außerhalb der genannten Richtung')
            sig=ansicht(a)
            if sig not in treffer:
                zeichen+=sum(map(len,sig))
                if zeichen>3000000 or len(treffer)>=25000:raise ValueError('Zu viele Zielwerte für eine kompakte Sichtprüfung')
                treffer[sig]=tuple(a.values())
    if not treffer:raise ValueError('Kein bewertbares Ergebnis')
    laenge=len(next(iter(treffer)))
    for a in raster():
        z+=1;s=ansicht(a)
        if len(s)!=laenge:raise ValueError('Anzahl der angezeigten Werte wechselt')
        if gut(a):
            if s not in treffer:raise ValueError('Anzeige nicht reproduzierbar')
            continue
        if s not in treffer:continue
        eintrag=dict(anzeige=list(s),angenommen=marke(dict(zip(ids,treffer[s]))),abgelehnt=marke(a))
        if erlaubt(a):
            schlecht+=1
            if len(konflikte)<5:konflikte.append(eintrag)
        else:
            getrennt+=1
            if len(ausnahmen)<5:ausnahmen.append(eintrag)
    if z!=n:raise RuntimeError('Raster unvollständig')
    return dict(ok=schlecht==0,stellungen=z,zielanzeigen=len(treffer),widersprueche=schlecht,beispiele=konflikte,
        getrenntDurchRichtung=getrennt,getrennteBeispiele=ausnahmen,
        richtung=None if richtung is None else dict(feld=feld,vergleich=op,grenze=str(grenze),frage=satz))
