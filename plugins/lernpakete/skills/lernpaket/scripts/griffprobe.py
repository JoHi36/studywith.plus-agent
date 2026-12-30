"""Handgriffe auf einer Lernfläche mit echten Zeigerereignissen im lokalen Browser nachspielen."""
import math,json
from pathlib import Path
from urllib.parse import urlparse
def zahl(x):return type(x) in (float,int) and math.isfinite(x)
def punkt(b,ort,versatz=(0,0)):
 if not isinstance(ort,(tuple,list)) or not isinstance(versatz,(tuple,list)) or len(ort)!=2 or len(versatz)!=2:raise ValueError('Zwei Koordinaten erforderlich')
 if not all(zahl(v) and 0<=v<=1 for v in ort) or not all(zahl(v) for v in versatz):raise ValueError('Die Position muss relativ zur Zeichenfläche angegeben werden')
 if not all(zahl(b.get(k)) for k in ('x','y','width','height')) or min(b['width'],b['height'])<=0:raise ValueError('Zeichenfläche ohne Fläche')
 innen=[v*b[k]+a for k,v,a in zip(('width','height'),ort,versatz)]
 if any(not (0<=v<b[k]) for k,v in zip(('width','height'),innen)):raise ValueError('Ziel außerhalb der Zeichenfläche')
 return [b['x']+innen[0],b['y']+innen[1]]
def plan(felder,vorher,soll,toleranz):
 if not felder or not isinstance(soll,dict) or soll.keys()-felder.keys():raise ValueError('Nur bekannte Felder angeben. Ein leeres Wörterbuch erwartet, dass jedes Feld gleich bleibt.')
 if not isinstance(toleranz,dict) or toleranz.keys()-soll.keys():raise ValueError('Spielraum nur für explizite Erwartungen')
 if set(vorher)!=set(felder):raise ValueError('Feld fehlt')
 for k,f in felder.items():
  if not all(zahl(f.get(n)) for n in ('min','max','step')) or f['step']<=0 or f['min']>=f['max']:raise ValueError('Ungeeignete Skala')
  def passt(x):
   if not zahl(x) or not f['min']<=x<=f['max']:return False
   n=(x-f['min'])/f['step']
   return abs(n-round(n))<1e-6
  if not passt(vorher[k]) or not passt(soll.get(k,vorher[k])):raise ValueError('Messpunkt liegt außerhalb des Rasters')
  t=toleranz.get(k,0)
  if not zahl(t) or t<0 or t>f['step']+1e-10:raise ValueError('Für Grenzproben höchstens einen Schritt Spielraum angeben')
 return {**vorher,**soll}
def abgleich(ist,soll,toleranz):
 if set(ist)!=set(soll):return False
 return all(zahl(v) and abs(v-soll[k])<=toleranz.get(k,0)+1e-8 for k,v in ist.items())
class Hand:
 def __init__(self,seite,rahmen,flaeche='#modell',touch=None):
  u=urlparse(seite.url)
  if u.scheme!='file' and not (u.scheme in ('http','https') and u.hostname in ('localhost','127.0.0.1','::1')):raise ValueError('Nur an der lokalen Prüffassung einsetzen')
  self.p=seite;self.fr=rahmen
  if rahmen not in seite.frames:raise ValueError('Falscher Rahmen')
  self.el=self.fr.locator(flaeche)
  self.el.wait_for(state='visible')
  if touch is not None and type(touch)!=bool:raise ValueError('touch muss boolesch sein')
  self.touch=seite.evaluate('navigator.maxTouchPoints>0') if touch is None else touch
  self.fr.wait_for_function('()=>!!window.plus&&plus.live&&!plus.open&&!!plus.inputs?.length')
  f=self.fr.evaluate("()=>plus.inputs.map(({id,min,max,step})=>({id,min,max,step}))")
  self.felder={q['id']:q for q in f}
  if len(f)!=len(self.felder):raise ValueError('Doppelte Felder')
  self.liste=[]
 def werte(self):
  return self.fr.evaluate('()=>Object.fromEntries(plus.inputs.map(a=>[a.id,plus.value(a.id)]))')
 def box(self):
  box=self.el.bounding_box()
  if not box:raise ValueError('Nicht sichtbare Lernfläche')
  return box
 def griff(self,name,von,bis,soll,versatz=(0,0),toleranz=None,schritte=7,fest=True):
  if not name or type(schritte)!=int or not 1<=schritte<=32:raise ValueError('Griff benennen und 1 bis 32 Wegstücke verwenden')
  tol={} if toleranz is None else toleranz
  vor=self.werte();ziel=plan(self.felder,vor,soll,tol)
  box=self.box();b=punkt(box,bis,versatz);a=punkt(box,von) if von is not None else b
  wissen={'griff':name,'schritte':schritte,'touch':self.touch,'von':a,'bis':b,'versatz':list(versatz),'rahmen':box,'vorher':vor,'erwartet':ziel,'spielraum':tol,'ok':False}
  self.liste.append(wissen)
  for xy in [a,b]:
   if self.fr!=self.p.main_frame:
    frame=self.fr.frame_element()
    if not frame.evaluate('(el,v)=>document.elementFromPoint(...v)===el',xy):raise AssertionError('Ein Element des Players verdeckt '+name)
   x,y=xy
   if not self.el.evaluate('(el,v)=>{const b=el.getBoundingClientRect();return el.contains(document.elementFromPoint(b.left+v[0],b.top+v[1]))}',[x-box['x'],y-box['y']]):raise AssertionError('Die Zeichenfläche ist verdeckt')
  if von is None:
   if self.touch:self.p.touchscreen.tap(*b)
   else:self.p.mouse.click(*b)
  elif self.touch:
   c=self.p.context.new_cdp_session(self.p);aktiv=False
   try:
    for j in range(schritte+1):
     f=j/schritte
     x,y=(k+(l-k)*f for k,l in zip(a,b))
     c.send('Input.dispatchTouchEvent',dict(type='touchMove' if j else 'touchStart',touchPoints=[dict(x=x,y=y,id=1)]));aktiv=True
    c.send('Input.dispatchTouchEvent',dict(type='touchEnd',touchPoints=[]));aktiv=False
   finally:
    if aktiv:c.send('Input.dispatchTouchEvent',dict(type='touchCancel',touchPoints=[]))
    c.detach()
  else:
   self.p.mouse.move(*a);self.p.mouse.down()
   try:self.p.mouse.move(*b,steps=schritte)
   finally:self.p.mouse.up()
  # Mehrere sichtbare Bilder und eine kurze Ruhephase. Die Aufgabe liefert die Werte, der Test schreibt keine.
  self.fr.evaluate('()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(()=>r(true))))')
  self.p.wait_for_timeout(145)
  ist=self.werte()
  if not abgleich(ist,ziel,tol):
   self.p.wait_for_timeout(220);ist=self.werte()
  wissen.update(ist=ist,ok=abgleich(ist,ziel,tol))
  if not wissen['ok'] and fest:raise AssertionError((name,ist,ziel))
  return wissen['ok']
 def wegprobe(self,name,von,bis,soll,schritte=(2,7,18),fest=True):
  """Denselben Hin- und Rückweg mit wenigen und vielen Zwischenereignissen ausführen."""
  if not isinstance(name,str) or not name.strip() or type(fest)!=bool:raise ValueError('Name und boolesches Prüfverhalten erforderlich')
  if not isinstance(schritte,(tuple,list)) or not 2<=len(schritte)<=6 or any(type(v)!=int or not 1<=v<=32 for v in schritte) or len(set(schritte))!=len(schritte):raise ValueError('Zwei bis sechs verschiedene Schrittzahlen zwischen 1 und 32 verwenden')
  box=self.box();start=self.werte()
  ziel=plan(self.felder,start,soll,{})
  if punkt(box,von)==punkt(box,bis) or ziel==start:raise ValueError('Zwei verschiedene Orte und eine echte Wertänderung sind nötig')
  for n in schritte:
   for richtung,a,b,vorher,nachher in (('hin',von,bis,start,ziel),('zurück',bis,von,ziel,start)):
    if not abgleich(self.werte(),vorher,{}):raise AssertionError('Startwert hat sich vor dem nächsten Wegstück verändert')
    ok=self.griff(name+' · '+richtung+' · '+str(n),a,b,nachher,schritte=n,fest=False)
    self.liste[-1].update(richtung=richtung,reihe=name)
    if not ok:
     if fest:raise AssertionError((name,richtung,n,self.liste[-1]['ist'],nachher))
     return False
  return True
 def bericht(self,pfad):
  out=Path(pfad)
  out.write_text(json.dumps(self.liste,ensure_ascii=False,indent=2))
  if not self.liste or any(not r['ok'] for r in self.liste):raise AssertionError('Unvollständige oder abweichende Handgriffe')
