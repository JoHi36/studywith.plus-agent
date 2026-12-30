"""Teilgerüste einzelner Monosaccharide für Haworth-Projektionen. Keine Gleichgewichte oder bevorzugten Ringgrößen."""
# Fischer von oben nach unten. R und L bezeichnen die Seite im Bild. Kein Bezug zu CIP.
_KETTEN={
 'glucose':('RLRR','CH₂OH'),'galactose':('RLLR','CH₂OH'),'mannose':('LLRR','CH₂OH'),
 'l-glucose':('LRLL','CH₂OH'),'fucose':('LRRL','CH₃'),
 'glucosamin':('RLRR','CH₂OH'),'nac':('RLRR','CH₂OH'),'galnac':('RLLR','CH₂OH'),
 'glucuronat':('RLRR','COO⁻'),
 'ribose':('RRR','CH₂OH'),'desoxy':('DRR','CH₂OH'),'fructose':('LRR','CH₂OH')}
_KERNE={'glucosamin':'NH₂','nac':'NHAc','galnac':'NHAc'}
def haworth(kette,anomer):
 """Eine gebräuchliche geschlossene Form. Ausgabe atombezogen mit 'oben' und 'unten'. Nicht genannte H an C sind implizit."""
 if type(kette)!=str or kette not in _KETTEN or type(anomer)!=str or anomer not in ('α','β'):
  raise ValueError('Bekannte Zuckerform und genau ein griechisches Anomerzeichen angeben.')
 z,ende=_KETTEN[kette]
 beginn=2 if kette=='fructose' else 1
 ist_d=z[-1]=='R'
 oben=ist_d==(anomer=='β')
 zweig='CH₂OH' if beginn==2 else None
 def seite(i,w,h,g=None):
  return dict(c=i,oben=h if w else g,unten=g if w else h)
 f=[seite(beginn,oben,'OH',zweig)]
 for i,lage in enumerate(z[:-1],beginn+1):
  gruppe=_KERNE.get(kette,'OH') if i==2 else 'OH'
  f.append(seite(i,lage=='L',gruppe if lage!='D' else None))
 f.append(seite(beginn+len(z),ist_d,ende))
 return dict(reihe='D' if ist_d else 'L',ringatome=1+len(f),zentren=f)

# Festes Vokabular und klinikweit verwendete Farbrollen. Keine Eingabe für Markup, Geometrie, Pfade oder Quellen.
from math import hypot
from html import escape
import base64

_INK='var(--ds-figure-ink, #fafafa)'
_LINIE='var(--ds-figure-line, #c7c7cc)'
_Q='color-mix(in srgb, '+_INK+' 64%, var(--ds-figure-protein-d, #7fd8cc))'
_A='color-mix(in srgb, '+_INK+' 64%, var(--ds-figure-protein-c, #ffc233))'
def _k(x):return str(round(x,2)) if type(x)==float else str(x)
class _Bild:
 def __init__(self,id,h,alt):
  self.id=id;self.h=h;self.alt=alt;self.textteile=[]
 def line(self,x,y,u,v,c,d):
  self.textteile.append(f'<path d="M{_k(x)} {_k(y)}L{_k(u)} {_k(v)}" fill="none" stroke="{c}" stroke-width="{_k(d)}" opacity="1"/>')
 def text(self,s,x,y,c,size,align,bold):
  self.textteile.append(f'<text x="{_k(x)}" y="{_k(y)}" font-size="{_k(size)}" text-anchor="{align}" font-weight="{bold}" fill="{c}">{escape(str(s))}</text>')
 def asset(self):
  raw=f'<svg xmlns="http://www.w3.org/2000/svg" width="1020" height="{self.h*3}" viewBox="0 0 340 {self.h}" role="img" font-family="Outfit, sans-serif" stroke-linecap="round" stroke-linejoin="round"><title>{escape(self.alt)}</title><defs></defs>'+''.join(self.textteile)+'</svg>'
  return dict(id=self.id,alt=self.alt,type='image/svg+xml',data=base64.b64encode(raw.encode()).decode(),credit='Studywith.plus · Eigene Lehrgrafik, schematisch.')
def zeichnung(zucker,anomer,nummern=False):
 if type(nummern)!=bool:raise ValueError('Nummerierung nur an oder aus.')
 m=haworth(zucker,anomer);sechs=m['ringatome']==6
 ps=[(274,94),(224,137),(112,137),(55,94),(120,53),(222,53)] if sechs else [(267,75),(223,135),(106,135),(64,78),(162,41)]
 worte=[]
 for e in m['zentren']:
  v=['C'+str(e['c'])]
  for ort in ('oben','unten'):
   if e[ort]:v.append(e[ort]+' '+ort)
  if len(v)==1:v.append('zwei H')
  worte.append(' '.join(v))
 b=_Bild('molekuel-hr-'+zucker+'-'+('a' if anomer=='α' else 'b')+('-nr' if nummern else ''),194,'Haworth-Projektion. Ring-O '+('rechts oben' if sechs else 'oben')+'. '+'; '.join(worte)+'.')
 for i,(x,y) in enumerate(ps):
  j=(i+1)%len(ps);u,v=ps[j]
  d=hypot(u-x,v-y);dx,dy=13*(u-x)/d,13*(v-y)/d
  a=i==len(ps)-1;c=j==len(ps)-1
  b.line(x+(dx if a else 0),y+(dy if a else 0),u-(dx if c else 0),v-(dy if c else 0),_INK,6.7 if i==1 else 4 if i in (0,2) else 2.25)
 b.text('O',ps[-1][0],ps[-1][1]+6,_INK,20,'middle',700)
 for i,e in enumerate(m['zentren']):
  x,y=ps[i]
  for ort,t in [('oben',-1),('unten',1)]:
   wort=e[ort]
   if not wort:continue
   u=19 if not sechs and i==0 and wort=='CH₂OH' else 0
   b.line(x,y,x+u,y+t*26,_INK,2.4)
   b.text(wort,x+u+u*.36,y+t*38+6,_A if 'N' in wort else _Q if wort=='OH' else _INK,18,'middle',670)
  if nummern:
   dx,dy=([(20,5),(21,16),(-20,17),(-21,6),(-22,-7)]if sechs else[(22,6),(22,18),(-21,18),(-22,5)])[i]
   b.text(str(e['c']),x+dx,y+dy,_LINIE,16,'middle',640)
 return b.asset()
