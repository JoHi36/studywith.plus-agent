"""Lösungsbilder nach Erfolg und Irrtum im lokalen Prüfplayer vergleichen."""
import base64,hashlib,math
from urllib.parse import urlparse
def pruefplan(felder,antwort):
 if not isinstance(felder,list) or not 1<=len(felder)<=16 or not isinstance(antwort,(list,tuple)) or len(felder)!=len(antwort):raise ValueError('1 bis 16 Felder vollständig angeben')
 def zahl(x):return type(x) in (float,int) and abs(x)<1e15 and math.isfinite(x)
 ids=set();korrekt=[];ziel=[]
 for a,v in zip(felder,antwort):
  if not isinstance(a,dict) or a.get('kind')!='number' or not isinstance(a.get('id'),str) or not a['id'] or a['id'] in ids:raise ValueError('Numerische Eingabe mit eigener ID erforderlich')
  ids.add(a['id'])
  lo,hi,w,r,eps=[a.get(k,d)for k,d in [('min',None),('max',None),('expected',None),('step',1),('tolerance',0)]]
  if not all(map(zahl,[lo,hi,w,r,v,eps])) or lo>=hi or r<1e-12 or eps<0:raise ValueError('Ungültiger Prüffall')
  for wert in (v,w):
   if not lo<=wert<=hi or abs(lo+round((wert-lo)/r)*r-wert)>1e-6:raise ValueError('Einstellung außerhalb des Rasters')
  korrekt.append(abs(w-v)<=eps+1e-8);ziel.append(w)
 return ziel,korrekt

def vergleich(original,abweichung):
 if not original['richtig'] or not all(original['richtig']) or all(abweichung['richtig']) or any(original[k]!=abweichung[k] for k in ('kennung','ziel','ansicht','format')):raise ValueError('Ein richtiger und ein abweichender Versuch derselben Aufgabe und Ansicht nötig')
 return {'gleichesBild':original['bild']==abweichung['bild'],'gleicherAlternativtext':original['text']==abweichung['text']}

def bild(fr):
 el=fr.locator('#modell')
 raw,alt,format=el.evaluate("""e=>{
  if(!(e instanceof HTMLCanvasElement)||!e.width||!e.height||e.width*e.height>4000000)throw Error('Begrenzte Zeichenfläche erwartet');
  const a=e.getAttribute('aria-label')||'';
  if(!a.trim()||a.length>4096)throw Error('Alternativtext fehlt oder zu lang');
  return [e.toDataURL('image/png').split(',')[1],a,[e.width,e.height]]
 }""")
 return hashlib.sha256(base64.b64decode(raw,validate=True)).hexdigest(),alt,format

def versuch(pg,fr,stufe,antwort,*,weiter=False,foto=None):
 """Auf einer frischen Stufe. Aufrufer wählt die Stufe und beendet die lokale Seite."""
 from player import wert_bereit,gezeichnet
 u=urlparse(pg.url)
 if (u.scheme!='file' and not (u.scheme in ('http','https') and u.hostname in ('localhost','127.0.0.1','::1'))) or fr not in pg.frames or fr==pg.main_frame:raise ValueError('Nur an der lokalen Prüffassung einsetzen')
 felder=stufe['inputs'];ziel,korrekt=pruefplan(felder,antwort)
 gezeichnet(fr)
 ctl=fr.locator('input[type=range]')
 if ctl.count()!=len(felder):raise ValueError('Zahl der Regler weicht ab')
 for j,(f,v) in enumerate(zip(felder,antwort)):
  ctl.nth(j).evaluate("(e,v)=>{e.value=v;e.dispatchEvent(new Event('input',{bubbles:true}))}",v)
  wert_bereit(fr,f,v)
 gezeichnet(fr)
 if fr.evaluate("plus.open||plus.inputs.some(f=>plus.result(f.id))"):raise ValueError('Vorzeitig aufgedeckt')
 pg.locator('button.ds-rate.is-flip').last.click();gezeichnet(fr,True)
 auswertung='plus.inputs.map(a=>plus.result(a.id))'
 ergebnis=fr.evaluate(auswertung)
 if len(ergebnis)!=len(ziel) or any(abs(z-r['expected'])>1e-5 or abs(v-r['answered'])>1e-5 or (r['share']==1)!=gut for z,v,r,gut in zip(ziel,antwort,ergebnis,korrekt)):raise AssertionError('Eingaben falsch gewertet')
 wert,alt,format=bild(fr)
 if foto:foto('aufgedeckt',pg)
 anfang=pg.viewport_size
 kennung=hashlib.sha256((stufe['app']+'\0'+stufe['question']).encode('utf-8')).hexdigest()
 daten=dict(kennung=kennung,richtig=korrekt,versuch=list(antwort),ziel=ziel,originalbild=wert,originalformat=format,text=alt,ansicht=anfang)
 # Der native Fehlhinweis nimmt je nach Antwort eine weitere Zeile ein.
 # Nur die Höhe des Browserfensters ändern, bis beide Szenen ihr Seitenverhältnis erreichen.
 if anfang['height']<1100:
  pg.set_viewport_size(dict(width=anfang['width'],height=1100));pg.wait_for_timeout(380);gezeichnet(fr,True)
 norm,h,masse=bild(fr)
 if h!=alt or fr.evaluate(auswertung)!=ergebnis:raise AssertionError('Änderung beim Drehen oder Vergrößern')
 daten.update(bild=norm,format=masse)
 if weiter and pg.viewport_size!=anfang:
  pg.set_viewport_size(anfang);pg.wait_for_timeout(380);gezeichnet(fr,True)
  wert,alt,format=bild(fr)
 if weiter:
  if not fr.evaluate('plus.live'):raise AssertionError('Weiterlernen nicht möglich')
  vals=fr.evaluate('plus.inputs.map(a=>plus.value(a.id))')
  j=next((i for i in range(len(felder))if not korrekt[i]),0)
  a=felder[j]
  if vals[j]>a['min']+a.get('step',1):ctl.nth(j).press('ArrowLeft')
  else:ctl.nth(j).press('End' if abs(vals[j]-a['max'])>1e-5 else 'Home')
  wert_bereit(fr,a,vals[j],True);gezeichnet(fr,True)
  danach,t,_=bild(fr)
  if fr.evaluate(auswertung)!=ergebnis:raise AssertionError('Wertung nach Eingriff verändert')
  if wert==danach or t==alt:raise AssertionError('Kein erkennbarer Wechsel zum eigenen Versuch')
  if foto:foto('weiter',pg)
  daten.update(weiter=t,wertungKonstant=True)
 return daten
