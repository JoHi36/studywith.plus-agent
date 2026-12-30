"""Begrenzte Fischer-Projektionen auf der transparenten Zeichenfläche."""
from messband import fordere,wort,felder
from html import escape
from geruest import farbe
import re,base64

_ende={'CHO','COOH','CH₂OH','CH₃','CH₂SH','COO⁻'}
_seite={'OH':'HO','NH₂':'H₂N','NH₃⁺':'⁺H₃N','SH':'HS','Cl':'Cl','Br':'Br','F':'F','CH₃':'H₃C'}

def projektion(oben,unten,reihe):
    """Erwartet eine bis vier H-tragende Kreuzungen. Jede Zeile benennt die Position der anderen Gruppe."""
    fordere(type(oben)==str and type(unten)==str and oben in _ende and unten in _ende,'Zulässige Endgruppen wählen.')
    fordere(type(reihe)==list and 1<=len(reihe)<=4,'Eine bis vier Kreuzungen wählen.')
    fordere(len(reihe)>1 or oben!=unten,'Ein einzelnes Zentrum erfordert verschiedene Endgruppen.')
    z=[]
    for j,k in enumerate(reihe):
        fordere(type(k)==list and len(k)==2 and all(type(t)==str for t in k),'Je Zeile Gruppe und Seite angeben.')
        g,s=k
        fordere(g in _seite and s in ('links','rechts'),'Gruppe und Seite aus der Auswahlliste wählen.')
        fordere(g!='CH₃' or not (j==0 and oben==g or j==len(reihe)-1 and unten==g),'Die Kreuzung hätte zwei identische Methylgruppen.')
        z.append([_seite[g],'H'] if s=='links' else ['H',g])
    return dict(oben=oben,unten=unten,zeilen=z)

def zeichnen(kennung,alt,projektionen):
    """Eine Projektion oder ein Paar mit gemeinsamen Endgruppen. Die Konfiguration wird nicht geraten."""
    fordere(type(kennung)==str and re.fullmatch('[a-z][a-z0-9-]{1,61}',kennung),'Kurze Bildkennung wählen.')
    wort(alt,320)
    fordere(type(projektionen)==list and 1<=len(projektionen)<=2,'Eine oder zwei Projektionen.')
    d=[]
    for z in projektionen:
        felder(z,'oben unten reihe')
        d.append(projektion(**z))
    n=len(d[0]['zeilen'])
    fordere(all(len(b['zeilen'])==n and d[0]['oben']==b['oben'] and d[0]['unten']==b['unten'] for b in d),'Gleiche Endgruppen und Zeilenzahl für das Paar verwenden.')
    h=[0,147,166,185,211][n]
    oben=19;unten=h-19;abstand=(unten-oben)/(n+1)
    if n==4:abstand=34
    teile=[]
    def text(t,x,y,c):
        st=18 if len(t)<5 else 17
        teile.append(f'<text x="{x}" y="{round(y+6,2)}" font-size="{st}" font-weight="620" text-anchor="middle" fill="{farbe(c)}">{escape(t)}</text>')
    def linie(x,y,a,b):
        teile.append(f'<path d="M{x} {round(y,2)}L{a} {round(b,2)}" fill="none" stroke="{farbe("C")}" stroke-width="2.1"/>')
    for x,p in zip([170]if len(d)==1 else [85,255],d):
        text(p['oben'],x,oben,'C');text(p['unten'],x,unten,'C')
        linie(x,oben+15,x,unten-15)
        for j,(l,r)in enumerate(p['zeilen']):
            y=(oben+unten)/2+(j-(n-1)/2)*abstand
            for t,sign in ((l,-1),(r,1)):
                typ='C'if t in ('H','CH₃','H₃C')else 'N'if 'N' in t else 'O'if 'O' in t else 'S'if 'S' in t else t
                text(t,x+sign*56,y,typ)
                linie(x,y,x+sign*(42 if len(t)==1 else 34 if len(t)==2 else 29 if len(t)==3 else 22),y)
    s=f'<svg xmlns="http://www.w3.org/2000/svg" width="1020" height="{h*3}" viewBox="0 0 340 {h}" role="img" font-family="Outfit, sans-serif" stroke-linecap="round"><title>{escape(alt)}</title>'+''.join(teile)+'</svg>'
    return dict(id=kennung,alt=alt,type='image/svg+xml',data=base64.b64encode(s.encode()).decode('ascii'),credit='Studywith.plus · Eigene Fischer-Projektion. Horizontale Bindungen zeigen nach vorn.')
