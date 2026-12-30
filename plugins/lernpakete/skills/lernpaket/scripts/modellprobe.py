"""Fachliche Gegenprobe für native numerische Regler. Ausschließlich lokale Auswertung.
Eine unabhängig hergeleitete Regel, ohne Zugriff auf den Zielwert, wird gegen jede
Kombination der diskreten Eingaben verglichen. Kein Ausführen des Widget-Quelltexts.
"""
from fractions import Fraction
from itertools import product
from math import prod
from collections import Counter
import json, hashlib
from pathlib import Path
F=Fraction
def zahl(x):
    if type(x) not in (int,float) and not isinstance(x,F):
        raise ValueError('Ein endlicher Zahlenwert wird benötigt')
    return F(str(x))
def werte(f):
    if f.get('kind')!='number' or 'expected' not in f:
        raise ValueError('Nur direkt bewertete Zahlenfelder. Für example und score die eigene Bewertungsfunktion separat prüfen.')
    if not isinstance(f.get('id'),str) or not f.get('id'):raise ValueError('Feldkennung fehlt')
    lo,hi,st=map(lambda k:zahl(f[k]),('min','max','step'))
    if hi<=lo or st<=0 or ((hi-lo)/st).denominator!=1:raise ValueError('Ungültiges Schrittgitter')
    ziel,start=zahl(f['expected']),zahl(f['start'])
    tol=zahl(f.get('tolerance',0))
    if tol<0:raise ValueError('Negative Toleranz')
    for v in (ziel,start):
        if not lo<=v<=hi or ((v-lo)/st).denominator!=1:
            raise ValueError('Start oder Ziel ist auf diesem Raster unerreichbar')
    if abs(start-ziel)<=tol:raise ValueError('Start erfüllt bereits das Ziel eines Pflichtfelds')
    return (lo,st,int((hi-lo)/st)+1,ziel,tol)
def gegenprobe(felder,regel,*,invariante=None,titel='',limit=250000):
    """Prüft alle Wertekombinationen. regel und invariante erhalten ein Wörterbuch aus Feld-ID und Fraction.
    Die Regel bildet ausschließlich die an Lernende gestellte fachliche Bedingung ab.
    Sie gibt genau True oder False zurück. Keine Musterlösung als Regel kopieren.
    Die optionale Invariante muss bei jeder Kombination gelten.
    """
    if not felder or not callable(regel):raise ValueError('Felder und Regel erforderlich')
    ids=[f['id'] for f in felder]
    if len(set(ids))!=len(ids):raise ValueError('Feldkennung doppelt')
    pl=[werte(f) for f in felder]
    n=prod(a[2] for a in pl)
    if n>limit:raise ValueError(f'{n} Stellungen. Analytisch prüfen und begründete Stichproben getrennt dokumentieren.')
    anzahl=Counter();fehler=[]
    for indices in product(*(range(a[2]) for a in pl)):
        x={k:l+s*i for k,(l,s,_,_,_),i in zip(ids,pl,indices)}
        korrekt=regel(dict(x))
        if type(korrekt) is not bool:raise ValueError('Regel muss einen Wahrheitswert liefern')
        maschine=all(abs(x[k]-t)<=r for k,(_,_,_,t,r) in zip(ids,pl))
        erhaltung=True if invariante is None else invariante(dict(x))
        if type(erhaltung) is not bool:raise ValueError('Invariante muss einen Wahrheitswert liefern')
        anzahl['stellungen']+=1
        if korrekt:anzahl['fachlichRichtig']+=1
        if maschine:anzahl['lautEingabenRichtig']+=1
        if korrekt and not maschine:anzahl['zuUnrechtAbgelehnt']+=1
        if maschine and not korrekt:anzahl['zuUnrechtAkzeptiert']+=1
        if not erhaltung:anzahl['invarianteVerletzt']+=1
        if (korrekt!=maschine or not erhaltung) and len(fehler)<5:
            fehler.append(dict(eingaben={k:str(v) for k,v in x.items()},fachlich=korrekt,wertung=maschine,invariante=erhaltung))
    if anzahl['stellungen']!=n:raise RuntimeError('Abbruch vor dem Ende der Gegenprobe')
    ausgabe=dict(titel=titel,felder=ids,stellungen=n,fachlichRichtig=anzahl['fachlichRichtig'],lautEingabenRichtig=anzahl['lautEingabenRichtig'],zuUnrechtAbgelehnt=anzahl['zuUnrechtAbgelehnt'],zuUnrechtAkzeptiert=anzahl['zuUnrechtAkzeptiert'],invarianteVerletzt=anzahl['invarianteVerletzt'],abweichungen=fehler)
    ausgabe['ok']=bool(anzahl['fachlichRichtig']) and not fehler
    return ausgabe
class Pruefstand:
    def __init__(self,datei):
        raw=Path(datei).read_bytes()
        self.sha=hashlib.sha256(raw).hexdigest()
        self.paket=json.loads(raw)
        self.stufen={}
        for f in self.paket['fragments']:
            for n,t in enumerate([f,*f.get('stufen',[])],1):
                if t.get('shell')=='app':
                    k=(f['id'],n)
                    if k in self.stufen:raise ValueError('Doppelte Stufenkennung')
                    self.stufen[k]=t
        self.geprueft={}
    def pruefe(self,id,stufe,titel,regel,*,invariante=None,limit=250000):
        k=(id,stufe)
        if k not in self.stufen or k in self.geprueft:raise ValueError('Ungültige oder bereits geprüfte Modellstufe')
        if not titel.strip():raise ValueError('Fachliche Bedingung fehlt')
        ergebnis=gegenprobe(self.stufen[k]['inputs'],regel,invariante=invariante,titel=titel,limit=limit)
        ergebnis.update(id=id,stufe=stufe)
        self.geprueft[k]=ergebnis
        return ergebnis
    def bericht(self):
        offen=[dict(id=k[0],stufe=k[1]) for k in sorted(self.stufen) if k not in self.geprueft]
        liste=list(self.geprueft.values())
        return dict(sha256=self.sha,pruefungen=liste,ohneGegenprobe=offen,stellungen=sum(r['stellungen'] for r in liste),alleGeprueftenKorrekt=bool(liste) and all(t['ok'] for t in liste),alleModelleErfasst=bool(liste) and not offen,grenze='Mathematischer Vergleich mit direkt bewerteten Eingaben. Anzeige, Animation, Interaktion, Laufzeitwertung und echte Lernwirkung sind getrennt zu prüfen.')
    def sichern(self,datei):
        r=self.bericht()
        with Path(datei).open('x') as out:json.dump(r,out,ensure_ascii=False,indent=2)
        if not r['alleGeprueftenKorrekt']:raise ValueError('Fachliche Abweichung. Siehe Einzelprotokoll.')
        return r
