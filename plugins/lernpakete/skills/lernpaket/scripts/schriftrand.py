"""Nur numerische Maße und Klartext in den Messkontext bringen."""
import math,base64,re
from xml.etree import ElementTree as ET

def mass(x,zahl=100000):
 if not isinstance(x,str) or len(x)>35 or not re.fullmatch(r'[-+]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:e[-+]?[0-9]{1,3})?(?:px)?',x.strip(),re.I):raise ValueError('Maß')
 n=float(x.strip().removesuffix('px'))
 if not math.isfinite(n) or abs(n)>zahl:raise ValueError('Maß')
 return n

def randtexte(kopie):
 """Formeln und Texte mit einfacher Grundlinie. Komplexere Satzformen markieren."""
 arten={'sans-serif':0,'Outfit, sans-serif':1,'Outfit':1,'Arial':0,'Arial, sans-serif':0,'serif':2,'monospace':3}
 einzel=[];offen=[];anzahl=0
 for a in kopie['assets']:
  if a['type']!='image/svg+xml':continue
  name=a['id'];svg=base64.b64decode(a['data'],validate=True)
  if len(svg)>4*1024*1024 or b'\x00' in svg or re.search(br'<!\s*(DOCTYPE|ENTITY)',svg,re.I):raise ValueError('Nur kompakte SVG in UTF-8 ohne Entitäten.')
  wurzel=ET.fromstring(svg.decode('utf-8-sig'))
  kurz=lambda u:u.tag.split('}')[-1]
  if kurz(wurzel)!='svg':raise ValueError('SVG-Wurzel fehlt')
  box=None
  try:
   if 'viewBox' in wurzel.attrib:
    x,y,b,h=[mass(t)for t in re.split(r'[\s,]+',wurzel.get('viewBox','').strip())]
   else:x=y=0;b=mass(wurzel.get('width'));h=mass(wurzel.get('height'))
   if min(b,h)>0:box=(x,y,b,h)
  except (ValueError,TypeError):pass
  spezial=any(kurz(t) in ('style','use')for t in wurzel.iter())
  if any(kurz(t)=='use' for t in wurzel.iter()):offen.append(dict(bild=name,grund='Wiederverwendete SVG-Elemente'))
  def gang(t,attrs,sonder,tiefe):
   nonlocal anzahl
   if tiefe>80:raise ValueError('Verschachtelung')
   tag=kurz(t)
   if tag in ('defs','clipPath','mask','pattern','symbol','marker','metadata','title','desc'):return
   if tag=='svg' and tiefe:sonder=True
   s={**attrs,**{k:v for k,v in t.items() if k in ('font-family','font-size','font-weight','text-anchor')}}
   sonder=sonder or tag not in ('svg','g','text') or bool(set(t.attrib).intersection({'style','class','font','font-stretch','font-variant','font-style','filter','mask','clip-path','rotate','transform','textLength','lengthAdjust','dx','dy','letter-spacing','word-spacing','kerning','writing-mode','direction','visibility','display','dominant-baseline','alignment-baseline','baseline-shift','{http://www.w3.org/XML/1998/namespace}space'}))
   if tag=='text':
    anzahl+=1
    if anzahl>40000:raise ValueError('Schriftproben aufteilen')
    wort=' '.join(''.join(t.itertext()).split())
    if not wort:return
    try:
     if sonder or box is None or len(t) or len(wort)>256:raise ValueError('Satz')
     x=mass(t.get('x','0'));y=mass(t.get('y','0'))
     z=mass(s.get('font-size','16'),512)
     g=s.get('font-weight','400');g={'normal':'400','bold':'700'}.get(g,g)
     if not re.fullmatch(r'[0-9]{1,4}',g) or not 1<=int(g)<=1000 or z<1:raise ValueError('Schrift')
     anker={'middle':1,'end':2,'start':0}[s.get('text-anchor','start')]
     art=arten[s.get('font-family','serif')]
     einzel.append(dict(bild=name,text=wort,x=x,y=y,g=int(g),z=z,k=anker,a=art,box=box))
    except (ValueError,KeyError):
     offen.append(dict(bild=name,text=wort[:60],grund='Satz oder Maße von Hand prüfen'))
    return
   for u in t:gang(u,s,sonder,tiefe+1)
  gang(wurzel,{},spezial,0)
 return einzel,offen

# Keine fremde SVG, keine Paketschrift und kein Stil aus einem Lernpaket wird ausgeführt.
schrift="""teile=>{
 const c=document.createElement('canvas').getContext('2d');
 c.direction='ltr';c.textBaseline='alphabetic';
 return teile.map(t=>{
  const [x,y,w,h]=t.box;
  const varianten=t.a===1?[1,0]:[t.a];
  return varianten.map(i=>{
   c.font=t.g+' '+t.z+'px '+['sans-serif','Outfit, sans-serif','serif','monospace'][i];
   c.textAlign=['left','center','right'][t.k];
   const m=c.measureText(t.text);
   const v=[t.x-m.actualBoundingBoxLeft-x,t.y-m.actualBoundingBoxAscent-y,
            x+w-t.x-m.actualBoundingBoxRight,y+h-t.y-m.actualBoundingBoxDescent];
   if(!v.every(Number.isFinite))throw Error('Glyphenmaße');
   return v.map(d=>Math.round(d*1000)/1000)
  })
 })
}"""
def auswertung(texte,offen,werte):
 if len(texte)!=len(werte):raise ValueError('Unvollständige Schriftprobe')
 pruefen=[]
 for zeile,fall in zip(texte,werte):
  if len(fall)!=(2 if zeile['a']==1 else 1) or not all(len(k)==4 and all(type(z)in(int,float) and math.isfinite(z) for z in k)for k in fall):raise ValueError('Fehlende Maße')
  rand=[s for i,s in enumerate(('links','oben','rechts','unten')) if min(k[i]for k in fall)<0]
  if rand:pruefen.append(dict(bild=zeile['bild'],text=zeile['text'][:60],rand=rand,abstaende=fall))
 return dict(gemessen=len(texte),pruefen=pruefen,manuell=offen)
def messen(pg,kopie):
 t,m=randtexte(kopie)
 return auswertung(t,m,pg.evaluate(schrift,t) if t else [])
