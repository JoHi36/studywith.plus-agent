"""Prüft offene SVG-Beschriftungen mit den Farben der aktuellen Offline-Vorlage.
Die SVG wird nur als XML gelesen. Die lokale Prüffrage enthält keinen Paketcode.
"""
from pathlib import Path
import math,sys,re,json,base64,hashlib,io,shutil,argparse,tempfile
import xml.etree.ElementTree as ET

def luminanz(c):
 if not isinstance(c,(list,tuple)) or len(c)!=3 or any(type(a) is not int or not 0<=a<=255 for a in c):raise ValueError('RGB-Wert')
 x=(v/255 for v in c)
 r,g,b=(v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4 for v in x)
 return .2126*r+.7152*g+.0722*b

def kontrast(v,h):
 a,b=sorted((luminanz(v),luminanz(h)))
 return (b+.05)/(a+.05)

def rollen(folge,toleranz=18):
 """Gleiche Bedeutung in einer Ansicht muss denselben Farbton behalten, auch bei Seitenwechsel."""
 if not isinstance(folge,(list,tuple)) or len(folge)<2 or type(toleranz) not in [int,float] or not 0<=toleranz<=255:raise ValueError('Mindestens zwei Ansichten eines Themas und eine gültige Farbabweichung angeben.')
 basis=folge[0]
 if type(basis)!=dict or len(basis)<2 or not all(isinstance(k,str) and k.strip() for k in basis):raise ValueError('Mindestens zwei benannte Bedeutungen.')
 for j,d in enumerate(folge,1):
  if not isinstance(d,dict) or set(d)!=set(basis):raise ValueError('Bedeutung fehlt in Ansicht '+str(j))
  for c in d.values():luminanz(c)
  for k,c in d.items():
   if math.dist(c,basis[k])>toleranz:raise ValueError('Farbwechsel in Ansicht '+str(j)+' bei '+k)
   if any(x!=k and list(c)==list(other) for x,other in d.items()):raise ValueError('Rollen haben dieselbe Farbe')
 return len(folge)

def transparenz(w):
 s=str(w).strip()
 try:r=float(s[:-1])/100 if s.endswith('%') else float(s)
 except ValueError:return None
 return r if math.isfinite(r) and 0<=r<=1 else None
def palette(svg,linien=False):
 if len(svg)>4*1024*1024 or b'\x00' in svg:raise ValueError('Nur kompakte SVG in UTF-8 verwenden.')
 if re.search(br'<!\s*(DOCTYPE|ENTITY)',svg,re.I):raise ValueError('SVG mit Dokumenttyp oder Entität getrennt prüfen.')
 wurzel=ET.fromstring(svg.decode('utf-8-sig'))
 if wurzel.tag.split('}')[-1]!='svg':raise ValueError('SVG-Wurzel fehlt.')
 def teile(k,farb,op):
  a=dict(farb)
  for name in ('fill','fill-opacity','stroke','stroke-opacity','color'):
   if name in k.attrib:a[name]=k.get(name)
  if k.get('style') or k.get('class') or k.get('filter') or k.get('mask'):a['spezial']=True
  deck=transparenz(k.get('opacity',1))
  d=None if deck==None or op==None else op*deck
  tag=k.tag.split('}')[-1]
  art='text' if tag in ('text','tspan','textPath') and (k.text or '').strip() else 'linie' if linien and tag in ('path','line','polyline') and a.get('stroke','none')!='none' else None
  if art:
   feld='fill' if art=='text' else 'stroke'
   c=a.get(feld,'black')
   if c=='currentColor':c=a.get('color','black')
   deck=transparenz(a.get(feld+'-opacity',1))
   alpha=d*deck if d!=None and deck!=None else None
   label=(k.text or '').strip()[:52] if art=='text' else k.attrib.get('d',tag)[:26]
   if alpha!=0:yield dict(art=art,beschriftung=label,farbe=c,alpha=alpha,manuell=bool(a.get('spezial')) or alpha is None or 'url(' in c or c=='none' or len(c)>400)
  for i in k:
   if i.tag.split('}')[-1] not in ('defs','clipPath','mask','pattern','symbol'):
    yield from teile(i,a,d)
 yield from teile(wurzel,{},1)
def belege(p,linien):
 bilder={a['id'] for a in p['assets'] if a['type']=='image/svg+xml'}
 if set(linien)-bilder:raise ValueError('Unbekannte Grafik bei --linien')
 for a in p['assets']:
  if a['type']!='image/svg+xml':continue
  for x in palette(base64.b64decode(a['data'],validate=True),a['id'] in linien):
   yield dict(bild=a['id'],**x)

# Die Farbwerte kommen aus der geöffneten, lokalen Prüfschablone. Keine SVG und kein CSS des Pakets ausführen.
farbwert=r"""({farben,boden})=>{
 const element=document.querySelector('[data-fragment-player]');
 if(!element)throw Error('Keine aktive Prüffläche');
 const s=getComputedStyle(element),bild=document.createElement('canvas'),ctx=bild.getContext('2d',{willReadFrequently:true});
 const rgb=(c,a,h)=>{
  if(c.length>400||!/^[-a-zA-Z0-9 .#,()%\s]+$/.test(c)||!CSS.supports('color',c)||/currentcolor|inherit|initial|revert|unset|url\(|var\(/i.test(c))return null;
  ctx.globalAlpha=1;ctx.fillStyle='rgb('+h.join(',')+')';ctx.fillRect(0,0,1,1);
  ctx.globalAlpha=a;ctx.fillStyle=c;ctx.fillRect(0,0,1,1);
  return Array.from(ctx.getImageData(0,0,1,1).data).slice(0,3)
 };
 return farben.map(item=>{
  const c=item.farbe.replace(/var\(\s*(--ds-figure-[\w-]+)(?:,\s*([^()]*?))?\s*\)/g,(a,k,b)=>s.getPropertyValue(k).trim()||b||a);
  return {wert:c,proben:boden.map(h=>item.manuell?null:rgb(c,item.alpha,h))}
 })
}"""
def pruefe(pfad,player,linien=()):
 from grundformen import sync_playwright,userpage
 from PIL import Image
 from pruefen import read
 p=read(pfad)
 obj=list(belege(p,linien))
 def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
 ergebnis=dict(sha256=sha(pfad),vorlage=sha(player),hinweis='Die Farben werden gegen den Rand der Lernfläche geprüft. Tatsächlicher Untergrund, Text auf Material, Verläufe und Kurvenbezug erfordern Sichtprüfung.',anzahl=len(obj),ansichten={})
 if not obj:return ergebnis
 if len(obj)>40000:raise ValueError('Große Zeichnungen einzeln prüfen.')
 f=dict(id='farbe',title='Farben',shell='select',question='Welcher Buchstabe steht zuerst im Alphabet?',options=[dict(text=l,correct=l=='A',why='A steht vor B.') for l in ['A','B']],statement='A steht vor B.',explanation='Die Reihenfolge beginnt mit A.')
 test=dict(format='plus',version=2,id='palette',title='Farbprobe',origin='Lokale Messung',terms=[],assets=[],sections=[dict(id='lesen',title='Lesen',fragments=['farbe'])],fragments=[f])
 with tempfile.TemporaryDirectory() as d,sync_playwright() as pw:
  quelle=Path(d)/'Rolle.plus';quelle.write_text(json.dumps(test,ensure_ascii=False))
  b=pw.chromium.launch(executable_path=shutil.which('chromium'))
  for theme in ['light','dark']:
   fehler=[]
   pg,_=userpage(b,quelle,player.read_text(),['farbe'],320,620,theme,fehler)
   pg.locator('[data-fragment-player]').first.wait_for(state='visible',timeout=20000)
   pg.evaluate('document.fonts.ready.then(()=>true)')
   bild=Image.open(io.BytesIO(pg.screenshot())).convert('RGB')
   boden=sorted({bild.getpixel((x,y)) for x in [6,313] for y in [182,310,447]})
   if theme=='light':
    from schriftrand import messen
    ergebnis['bildrand']=messen(pg,p)
   w=pg.evaluate(farbwert,dict(farben=obj,boden=boden))
   assert len(w)==len(obj)
   pg.close()
   if fehler:raise ValueError(fehler)
   ans=dict(untergrund=boden,pruefen=[],werte=[])
   for i,element in enumerate(obj):
    m=w[i];ziel=4.5 if element['art']=='text' else 3
    minimum=None if None in m['proben'] else min(kontrast(c,h) for c,h in zip(m['proben'],boden))
    eintrag=dict(**element,farbeAktiv=m['wert'],minimum=round(minimum,4) if minimum!=None else None,ziel=ziel)
    if minimum is None or minimum<ziel:ans['pruefen'].append(i)
    ans['werte'].append(eintrag)
   ergebnis['ansichten'][theme]=ans
  b.close()
 return ergebnis
if __name__=='__main__':
 a=argparse.ArgumentParser(description=__doc__)
 a.add_argument('paket',type=Path);a.add_argument('vorlage',type=Path);a.add_argument('ausgabe',type=Path)
 a.add_argument('--linien',nargs='*',default=[],help='Kennungen der Kurvengrafiken für die zusätzliche Strichprüfung')
 args=a.parse_args()
 r=pruefe(args.paket,args.vorlage,args.linien)
 with args.ausgabe.open('x') as out:json.dump(r,out,ensure_ascii=False,indent=2)
 print(r['anzahl'],'Farbrollen, davon einzeln sichten', {k:len(v['pruefen']) for k,v in r['ansichten'].items()})
