"""Freies Antippen von Bildmarken im nativen Prüfbild, ohne Zugriff auf den internen Spielerzustand."""
import math
def ordnen(t):
 if t.get('shell')!='select' or t.get('point') is not True or t.get('framed'):raise ValueError('Nur freies Antippen ohne vorgegebene Rahmen')
 z=t['targets'];given=t.get('given',[])
 if not isinstance(z,list) or not z or not isinstance(given,list) or any(type(i)!=int or not 0<=i<len(z) for i in given) or len(set(given))!=len(given):raise ValueError('Vorgaben prüfen')
 a={}
 for i,v in enumerate(z):
  if not isinstance(v,dict) or not isinstance(v.get('name'),str):raise ValueError('Bildstelle benennen')
  x,y,w,h=[v.get(k) for k in ('x','y','w','h')]
  if not all(type(q) in (float,int) and math.isfinite(q) for q in (x,y,w,h)) or min(x,y)<0 or min(w,h)<=0 or x+w>100.000001 or y+h>100.000001:raise ValueError('Unbrauchbare Zielzone')
  key=v['name'].strip()
  if not key or any(j['name'].strip().casefold()==key.casefold() for j in z[:i]):raise ValueError('Bildstellen eindeutig benennen')
  for j in z[:i]:
   if max(x,j['x'])<min(x+w,j['x']+j['w'])-1e-6 and max(y,j['y'])<min(y+h,j['y']+j['h'])-1e-6:raise ValueError('Überlappende Ziele zuerst visuell klären')
  if i not in given:a[key]=v
 if not a:raise ValueError('Kein offenes Ziel')
 return a
def mitte(v):return (v['x']+v['w']/2,v['y']+v['h']/2)
def daneben(alle,v,bereits):
 x,y=mitte(v)
 # Keine vorgegebene oder bereits gesetzte Marke treffen.
 def abstand(i,j,u):
  return math.hypot(max(u['x']-i,i-u['x']-u['w'],0),max(u['y']-j,j-u['y']-u['h'],0))
 kandidaten=[(i,j) for i in range(6,96,4) for j in range(6,96,4) if min(abstand(i,j,u) for u in alle)>=4 and all(math.hypot(i-k,j-l)>34 for k,l in bereits)]
 if not kandidaten:raise ValueError('Keine freie Gegenprobe. Bildaufteilung eigens prüfen.')
 return max(kandidaten,key=lambda q:math.hypot(q[0]-x,q[1]-y))
def pruefen(pg,t,ok,tastatur=False):
 from playwright.sync_api import TimeoutError as Wartezeit
 plan=ordnen(t);griffe=[]
 for _ in range(len(plan)):
  knopf=pg.locator('button.ds-point-field:visible')
  knopf.wait_for(state='visible')
  name=pg.locator('button.ds-thing.is-now:visible').first.inner_text().strip()
  if name not in plan:raise ValueError('Angezeigte Marke fehlt oder wurde schon gesetzt. '+name)
  v=plan.pop(name)
  assert (knopf.get_attribute('aria-label') or '').startswith(name),'Beschriftung des Bilds passt nicht zum Namen'
  r=knopf.bounding_box();x,y=mitte(v) if ok else daneben(t['targets'],v,[j['ziel'] for j in griffe])
  x0,y0=r['x']+x*r['width']/100,r['y']+y*r['height']/100
  breit=r['width']*v['w']/100;hoch=r['height']*v['h']/100
  probe=[(x0,y0)]
  if ok:
   if min(breit,hoch)<43.95:raise AssertionError(('Kleine Zielfläche',name,breit,hoch))
   probe=[(x0+i,y0+j) for i in (-20,0,20) for j in (-20,0,20)]
  if not knopf.evaluate('(el,p)=>p.every(([x,y])=>el.contains(document.elementFromPoint(x,y)))',probe):
   raise AssertionError(('Ziel verdeckt',name,x,y))
  if tastatur:
   knopf.focus()
   quer=knopf.locator('.ds-point-cross')
   if not quer.count():knopf.press('ArrowRight')
   quer.wait_for(state='visible')
   xx,yy=quer.evaluate('q=>[parseFloat(q.style.left),parseFloat(q.style.top)]')
   for d,links,rechts in ((x-xx,'ArrowLeft','ArrowRight'),(y-yy,'ArrowUp','ArrowDown')):
    for _ in range(round(abs(d)/2)):knopf.press(links if d<0 else rechts)
   u,w=quer.evaluate('q=>[parseFloat(q.style.left),parseFloat(q.style.top)]')
   if abs(u-x)>1.01 or abs(w-y)>1.01:raise AssertionError(('Kreuz nicht am Ziel',x,y,u,w))
   knopf.press('Enter')
   art='Tastatur'
  elif pg.viewport_size['width']<600:pg.touchscreen.tap(x0,y0);art='Berührung'
  else:pg.mouse.click(x0,y0);art='Maus'
  griffe.append(dict(name=name,art=art,ziel=[x,y],flaeche=[breit,hoch],frei=len(probe)))
  try:
   pg.wait_for_function("""n=>{
    const f=document.querySelector('button.ds-point-field');
    if(!f)return true;
    const k=document.querySelector('button.ds-thing.is-now');
    return !!k&&k.innerText.trim()!==n
   }""",arg=name,timeout=3900)
  except Wartezeit as e:
   grund='Das Fadenkreuz stand am Ziel, aber Enter setzte die Marke nicht. Eine mit Tastatur und Finger bedienbare Form verwenden.' if tastatur else 'Nach der Eingabe wechselte die aktive Marke nicht.'
   raise AssertionError(name+' · '+grund) from e
  pg.wait_for_timeout(120)
 assert not plan,'Eine Zielmarke fehlt'
 return griffe
