"""Räumt enge Skelettformeln durch starre Drehung auf. Kein Spiegeln oder Umzeichnen."""
import math
from geruest import zeichnen
from messband import fordere

_PLATZ=frozenset(('Zu enge Beschriftung oder übereinanderliegende Atome.',
                  'Zu wenig Platz für den Bindungsstrich.',
                  'Unleserliche Bindungslänge.',
                  'Eine Bindung verdeckt ein weiteres Atom.',
                  'Ringfläche zu klein.'))
_WINKEL=(0,)+tuple(w for j in range(5,91,5)for w in (j,-j))

def _drehen(orte,w):
    if not w:return [a[:] for a in orte]
    a=math.cos(math.radians(w));b=math.sin(math.radians(w))
    # Positive Determinante. Alle Atome erfahren dieselbe Transformation.
    return [[e,a*x-b*y,b*x+a*y] for e,x,y in orte]

def ausrichten(kennung,alt,orte,bindungen,*,hoehe=152,grenze=266,ladungen=None,oxo=None):
    """Liefert Bild und nachprüfbare Eingaben. Nur für frei drehbare Gerüste."""
    fordere(type(hoehe)is int and type(grenze)is int and 108<=hoehe<=grenze<=266,
            'Höhenbereich zwischen 108 und 266 erwartet.')
    def bild(orte,h):
        return zeichnen(kennung,alt,orte,bindungen,hoehe=h,ladungen=ladungen,oxo=oxo)
    # Der erste Durchgang prüft alle unveränderten Eingaben direkt im Renderer.
    try:
        g=bild(orte,hoehe)
    except ValueError as fehler:
        if str(fehler)not in _PLATZ:raise
    else:
        return dict(bild=g,orte=_drehen(orte,0),hoehe=hoehe,grad=0,versuche=1)
    # Höchstens 10 Höhen und 37 Winkel. Vorzug für kompakte, wenig gedrehte Bilder.
    stufen={h for h in (hoehe,152,172,185,194,204,217,230,252,grenze) if hoehe<=h<=grenze}
    reihe=sorted((20*h+7*abs(w),h,w)for h in stufen for w in _WINKEL if h!=hoehe or w)
    for n,(_,h,w)in enumerate(reihe,2):
        gedreht=_drehen(orte,w)
        if any(abs(q)>100 for _,x,y in gedreht for q in (x,y)):continue
        try:
            g=bild(gedreht,h)
        except ValueError as fehler:
            if str(fehler)not in _PLATZ:raise
        else:
            return dict(bild=g,orte=gedreht,hoehe=h,grad=w,versuche=n)
    raise ValueError('Kein lesbares Gerüst im vorgegebenen Höhenbereich. Eine andere Darstellung wählen.')
