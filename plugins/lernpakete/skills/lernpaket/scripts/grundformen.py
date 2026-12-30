"""Reale Bedienung der nativen SWP-Formen in der offiziellen Offline-Prüfvorlage."""
from pathlib import Path
from playwright.sync_api import sync_playwright
from pruefen import read
import argparse,sys,json,time,shutil,re,traceback,hashlib
def userpage(browser,package,template,ids,width,h,theme,errors,*,vorschau=None,alle_medien=False):
 p=read(package)
 tasks=[f for f in p['fragments'] if (f['id'] in ids if ids else f['shell']!='app')]
 if not tasks or (ids and set(ids)!={t['id'] for t in tasks}):raise ValueError('Keine passenden Aufgaben')
 p['fragments']=tasks;p['sections']=[dict(id='review',title='Prüfung',fragments=[t['id'] for t in tasks])]
 if vorschau is not None:
  from sichtmedien import voransicht
  p['assets'],vorschau['medienauswahl']=voransicht(p.get('assets',[]),tasks,alle_medien)
 if template.count('id="paket">null')!=1:raise ValueError('Prüfschablone prüfen')
 s=template.replace('id="paket">null','id="paket">'+json.dumps(p,ensure_ascii=False).replace('<',r'\u003c'))
 pg=browser.new_page(viewport=dict(width=width,height=h),locale='de-DE',color_scheme=theme,has_touch=width<600)
 pg.add_init_script(path=Path(__file__).with_name('beschriftung.js'))
 pg.set_default_timeout(3700);pg.set_default_navigation_timeout(35000)
 pg.route('**/*',lambda r:r.fulfill(body=s,content_type='text/html') if r.request.url=='http://localhost/test' else r.abort())
 pg.on('pageerror',lambda e: errors.append(str(e)[:200]))
 pg.goto('http://localhost/test')
 pg.wait_for_timeout(650)
 return pg,tasks
def startbild(p,t,probe,timeout=4300):
 # Auf die tatsächlich geladene Aufgabe warten. Ein gleiches erstes Wort genügt nicht.
 # Zwei gleiche Rechtecksätze aus aufeinanderfolgenden Bildern nach dem Schriftenladen.
 h=p.wait_for_function("""({auftrag,nummer})=>{
  const norm=s=>(s||'').normalize('NFC').replace(/[\\s\\u200b\\u00ad]+/g,'');
  const q=document.querySelector('[data-fragment-question=true]');
  const z=document.querySelector('button.ds-rate.is-flip:not(.is-next)');
  const neu=()=>{delete window.__swpBildbeleg;return false};
  if(!z||!z.getBoundingClientRect().width||document.fonts.status!=='loaded')return neu();
  if(auftrag&&(!q||norm(q.innerText)!==norm(auftrag)))return neu();
  const bilder=Array.from(document.querySelectorAll('img')).filter(a=>a.getBoundingClientRect().width);
  if(bilder.some(a=>!a.complete||a.naturalWidth<1))return neu();
  if(document.getAnimations().some(a=>(a.playState==='running'||a.pending)&&a.effect?.getTiming().iterations!==Infinity))return neu();
  const rechtecke=[q,z,...bilder,...document.querySelectorAll('button.ds-choice,div.ds-choice,.ds-pile-card:not(.is-under),input.ds-input,.ds-gap-input,.ds-board-name,button.ds-image,.ds-course-field,button.ds-point-field')].filter(Boolean).map(e=>{
    const {x,y,width,height}=e.getBoundingClientRect();
    return [x,y,width,height].map(v=>Math.round(v*10))
  });
  const a=JSON.stringify([nummer,rechtecke]);
  if(window.__swpBildbeleg!==a){window.__swpBildbeleg=a;return false}
  delete window.__swpBildbeleg;return true
 }""",arg={'auftrag':t.get('question',''),'nummer':time.monotonic_ns()%10**12},timeout=timeout,polling='raf')
 h.dispose()
 return p.evaluate(probe)
def pruefsicht(s):
 if not s.get('bereiche'):raise AssertionError('Kein Messbereich für die Eingabe. Manuell prüfen.')
 if any(s[k] for k in s if k!='bereiche'):raise AssertionError('Sichtbefund '+str(s)[:230])
def label(x,images):
 if isinstance(x,str):return x
 return images[x['asset']] if 'asset' in x else x['text']
def folgebild(pg,t,teil,nummer,belege):
 # Die erste Karte wird bereits vollständig vor der ersten Antwort gemessen.
 if not nummer:return
 s=startbild(pg,t,Path(__file__).with_name('sichtfeld.js').read_text())
 if belege is not None:belege.append(dict(art=teil,nummer=nummer+1,sicht=s))
 try:pruefsicht(s)
 except AssertionError as e:raise AssertionError(f'{teil} · Karte {nummer+1} · {e}') from e
def verbinde(pg,links,rechts):
 # Derselbe Fachbegriff kann links Produkt und rechts Vorläufer eines anderen Produkts sein.
 spalten=pg.locator('.ds-links-column:visible')
 if spalten.count()!=2:raise AssertionError('Zwei sichtbare Antwortspalten erwartet')
 for nr,txt in enumerate((links,rechts)):
  ort=spalten.nth(nr).get_by_role('button',name=txt,exact=True)
  if ort.count()!=1:raise AssertionError('Antwort in Spalte '+str(nr+1)+' fehlt oder ist nicht eindeutig')
  ort.click(timeout=1700)
  pg.wait_for_timeout(64)

def exercise(pg,t,ok,images,belege=None):
 # Nur sichtbare Interaktion mit dem Player. Kein Lesen interner Lösungsdaten.
 selbstwertung=t.get('form')=='groups' and t.get('blind')
 if t['shell']=='order' and t['form']=='sequence':
  target=[label(a,images) for a in t['items']]
  if not ok: target=target[::-1]
  sels=pg.locator('ol.ds-sort div.ds-choice')
  for j,term in enumerate(target):
   cur=sels.all_text_contents()
   n=cur.index(term)
   for step in range(n,j,-1):sels.nth(step).press('ArrowUp');pg.wait_for_timeout(26)
  assert sels.all_text_contents()==target,'Pfeiltasten haben die Reihenfolge nicht verändert'
 elif t['shell']=='order' and t['form']=='pairs':
  right=[label(x['right'],images) for x in t['pairs']]
  if not ok:right=right[1:]+right[:1]
  for pair,other in zip(t['pairs'],right):
   verbinde(pg,label(pair['left'],images),other)
 elif t['shell']=='order' and t['form']=='groups' and t.get('blind'):
  lookup={label(x,images):i for i,g in enumerate(t['groups']) for x in g['items']}
  for i in range(len(lookup)):
   card=pg.locator('button.ds-thing.is-now').first
   card.wait_for(state='visible',timeout=1700)
   folgebild(pg,t,'Gruppen',i,belege)
   txt=card.get_attribute('aria-label')
   group=lookup[txt]
   if not ok:group=(group+1)%len(t['groups'])
   pg.locator('button.ds-board-name').nth(group).click(timeout=1900)
   pg.wait_for_timeout(165)
 elif t['shell']=='enter' and 'course' in t:
  c=t['course'];vals=c['values'];y=c['y']
  frame=pg.locator('.ds-course-plot')
  frame.scroll_into_view_if_needed();box=frame.bounding_box()
  def draw(i,v):
   a=(v-y['from'])/(y['to']-y['from'])
   if not ok:a=1 if a<.5 else 0
   x0=box['x']+1+(box['width']-2)*i/(len(vals)-1)
   y0=box['y']+1+(box['height']-2)*(1-a)
   if pg.viewport_size['width']<600:pg.touchscreen.tap(x0,y0)
   else:pg.mouse.click(x0,y0)
  for i,v in enumerate(vals):
   if i not in t.get('given',[]):draw(i,v)
  pg.wait_for_timeout(120)
 elif t['shell']=='select' and t.get('point'):
  from zielpunkte import pruefen
  selbstwertung=True
  pruefen(pg,t,ok,tastatur=pg.viewport_size['width']==1280 and not ok)
 elif t['shell']=='select' and t.get('targets'):
  # Das Originalbild bleibt im Player. Die Nummer der aktuellen Klebemarke entscheidet.
  spots=pg.locator('button.ds-target.is-tape')
  namen=[z['name'] for z in t['targets']]
  assert len(namen)>1 and len(namen)==len(set(namen))==spots.count(),'Bildmarken müssen eindeutig sein'
  offen=set(range(len(namen)))
  while offen:
   j=next(i for i in offen if 'is-now' in spots.nth(i).get_attribute('class').split())
   wort=namen[(j+(0 if ok else 1))%len(namen)]
   knopf=pg.locator('button.ds-thing:not(.is-gone)').filter(has_text=re.compile('^'+re.escape(wort)+'$'))
   assert knopf.count()==1,('Bildwort nicht eindeutig anwählbar',wort)
   if pg.viewport_size['width']<600:knopf.tap(timeout=1900)
   elif ok:knopf.click(timeout=1900)
   else:
    # Im Player bestimmt das fokussierte Wort den Inhalt und die Ziffer die Bildstelle.
    assert 0<=j<9,'Zielnummer außerhalb der direkten Zifferntasten'
    knopf.focus()
    pg.keyboard.press(str(j+1))
   pg.locator('button.ds-target.is-tape.is-named').nth(len(namen)-len(offen)).wait_for(timeout=1600)
   assert spots.nth(j).get_attribute('aria-label').endswith(': '+wort),('Wort nicht an der gewählten Stelle',wort)
   offen.remove(j)
 elif t['shell']=='select' and 'matrix' in t:
  z=t['matrix'];cols=z['columns'];rows=z['rows'];givens=set(t.get('given',[]))
  if len(cols)==2 and z.get('one'):
   lookup={label(row,images):row['marks'][0] for i,row in enumerate(rows) if i not in givens}
   assert len(lookup)==len(rows)-len(givens),'Aussagen sind nicht eindeutig'
   selbstwertung=True
   anzahl=len(lookup)
   for i in range(anzahl):
    card=pg.locator('.ds-pile-card:not(.is-under)').last
    card.wait_for(state='visible')
    folgebild(pg,t,'Wischen',i,belege)
    actual=card.inner_text().strip()
    if not actual and card.locator('img').count():actual=card.locator('img').first.get_attribute('alt')
    assert actual in lookup,('Unbekannte oder erneut gezeigte Wischkarte',actual)
    target=lookup.pop(actual)
    if not ok:target=1-target
    # In der nativen zweiseitigen Matrix liegt die erste Spalte rechts.
    btn=pg.get_by_role('button',name=actual+' zu '+cols[target],exact=True)
    if not btn.count():
     btn=pg.locator('button.ds-pile-side').filter(has_text=re.compile(re.escape(cols[target])))
    assert btn.count()==1,('Keine eindeutige Wischseite',cols[target])
    if pg.viewport_size['width']<600:
     rect=btn.bounding_box()
     assert rect and btn.evaluate('(b)=>{let r=b.getBoundingClientRect();return b.contains(document.elementFromPoint(r.x+r.width/2,r.y+r.height/2))}'),'Wischziel verdeckt'
     pg.touchscreen.tap(rect['x']+rect['width']/2,rect['y']+rect['height']/2)
    else:btn.click()
    if i+1<anzahl:
     # Nächster Text oder neues Bild nach Ende der Wischbewegung. Die letzte Karte wertet von selbst.
     pg.wait_for_function("""(alt)=>{
       const karte=Array.from(document.querySelectorAll('.ds-pile-card:not(.is-under)')).at(-1)
       if(!karte||!karte.getBoundingClientRect().width)return false;
       const s=karte.innerText.trim()||karte.querySelector('img')?.alt;
       return !!s&&s!==alt
     }""",arg=actual,timeout=3900)
   assert not lookup,'Es blieben Wischkarten übrig'
  else:
   for i,row in enumerate(rows):
    if i in givens:continue
    marks=row['marks']
    if not ok:
     others=sorted(set(range(len(cols)))-set(marks))
     marks=others[:1] if z.get('one') else others or marks[:1]
    for j in marks:
     btn=pg.get_by_label(label(row,images)+': '+cols[j],exact=True)
     btn.check()
 elif t['shell']=='enter' and 'text' in t:
  vals=re.findall(r'{{(.*?)}}',t['text'])
  assert vals and len(vals)==pg.locator('input.ds-gap-input').count()
  for i,v in enumerate(vals):pg.locator('input.ds-gap-input').nth(i).fill(v.split('|')[0] if ok else 'unpassend')
 elif t['shell']=='enter' and 'expected' in t:
  a=t['expected'];num='number' in a
  if 'scale' in t:
   x=t['scale']; key=pg.locator('input[type=range]')
   lo=x['min'];hi=x['max'];desired=a['number'] if ok else max([lo,hi],key=lambda v:abs(v-a['number']))
   assert ok or abs(desired-a['number'])>a.get('tolerance',0),'Auf der Skala gibt es keine falsche Antwort'
   n=round((desired-lo)/x['step'])
   assert abs(lo+n*x['step']-desired)<1e-6,'Antwort liegt zwischen den Schritten'
   key.press('End');key.press('Home')
   if desired==hi:key.press('End')
   elif n>500:raise ValueError('Skala mit mehr als 500 Tastenanschlägen von Hand prüfen')
   else:
    for i in range(n):key.press('ArrowRight')
   assert abs(float(key.input_value())-desired)<1e-6,'Skala nicht eingestellt'
   pg.wait_for_timeout(90)
  else:
   v=str(a['number']).replace('.',',') if num else a['word']
   pg.locator('input.ds-input').fill(v if ok else ('-397' if num else 'unpassend'))
 elif t['shell']=='select' and 'options' in t and not t.get('each'):
  answer=[x for x in t['options'] if x.get('correct')]
  wrong=[x for x in t['options'] if not x.get('correct')]
  assert answer and (len(answer)==1 or t.get('multiple')),'Auswahl ohne eindeutige Lösung'
  if ok:choices=answer
  elif len(answer)>1:choices=answer[:-1]
  else:
   assert wrong,'Keine falsche Alternative'
   choices=wrong[:1]
  buttons=pg.locator('button.ds-choice')
  labels=buttons.evaluate_all("bs=>bs.map(b=>{let a=b.cloneNode(true);a.querySelectorAll('kbd,svg,small,[aria-hidden=true]').forEach(x=>x.remove());return a.textContent.trim()})")
  tokens=lambda x:''.join(x.split())
  if t.get('fixedOrder'):
   assert len(labels)==len(t['options']) and all(re.fullmatch(re.escape(tokens(k['text']))+'[0-9]?',tokens(txt)) for txt,k in zip(labels,t['options'])),'Die Reihenfolge der Lösungszeilen wurde verändert'
  used=[]
  for ch in choices:
   indices=[i for i,z in enumerate(labels) if tokens(z)==tokens(ch['text'])]
   if not indices:indices=[i for i,z in enumerate(labels) if re.fullmatch(re.escape(tokens(ch['text']))+'[0-9]?',tokens(z))]
   assert len(indices)==1 and indices[0] not in used,('Option nicht eindeutig',labels)
   used.append(indices[0])
   buttons.nth(indices[0]).click()
   if len(choices)>1:pg.wait_for_timeout(55)
 else:raise ValueError('Kein Bedienversuch für '+t['shell']+' '+t.get('form',''))
 if not selbstwertung and not pg.locator('.ds-rate.is-next').count():pg.locator('.ds-rate.is-flip:not(.is-next)').last.click(timeout=2450)
 pg.locator('.ds-rate.is-next').last.wait_for(state='visible',timeout=4100 if selbstwertung else 2400)
 verdict=pg.locator('.ds-answer-verdict[aria-label*="Bewertung ändern"]').first.get_attribute('aria-label',timeout=2100)
 assert (verdict.lower().startswith('gewusst'))==ok,('Wertung',verdict[:56],pg.locator('body').inner_text()[:96])
 return verdict[:31]
def regelbilder(auswahl,breite,thema):
 if type(auswahl) is not bool or type(breite) is not int or breite not in (320,390,1280) or thema not in ('dark','light'):
  raise ValueError('Bildauswahl nur in den sechs unterstützten Ansichten.')
 return not auswahl or breite==390 and thema=='dark'
def main():
 parser=argparse.ArgumentParser(description='Native Aufgaben mit ihren eigenen Inhalten im lokalen Originalplayer prüfen.')
 parser.add_argument('paket',type=Path);parser.add_argument('vorlage',type=Path);parser.add_argument('ziel',type=Path)
 parser.add_argument('--breite',type=int,choices=[320,390,1280],required=True)
 parser.add_argument('--thema',choices=['dark','light'],required=True)
 parser.add_argument('--ids',nargs='*')
 parser.add_argument('--bildauswahl',action='store_true',help='Alle Versuche ausführen. Regelbilder nur bei 390 px dunkel. Fehlerbilder immer sichern.')
 args=parser.parse_args()
 file=args.paket;tmpl=args.vorlage.read_text();w=args.breite;theme=args.thema
 bilder=regelbilder(args.bildauswahl,w,theme)
 out=args.ziel/(str(w)+'-'+theme)
 probe=Path(__file__).with_name('sichtfeld.js').read_text()
 errors=[]
 out.mkdir(exist_ok=True,parents=True)
 data=read(file)
 img={x['id']:x['alt'] for x in data.get('assets',[])}
 s={'sha256':hashlib.sha256(file.read_bytes()).hexdigest(),'breite':w,'thema':theme,'versuche':[]}
 if args.bildauswahl:s['regelbilder']=bilder
 with sync_playwright() as pw:
  b=pw.chromium.launch(executable_path=shutil.which('chromium'))
  for good in [True,False]:
   p,tasks=userpage(b,file,tmpl,args.ids,w,{320:620,390:784,1280:900}[w],theme,errors)
   for i,g in enumerate(tasks):
    if i:p.locator('.pruefseite-stand:visible').get_by_text('›',exact=True).click();p.wait_for_timeout(185)
    for n in [*range(2,len(g.get('stufen',[]))+2),1]:
     t=g if n==1 else g['stufen'][n-2]
     key=g['id']+'-'+str(n)+'-'+('gut' if good else 'falsch')
     item={'id':g['id'],'stufe':n,'richtig':good,'ok':False}
     try:
      if g.get('stufen'):p.locator('.pruefseite-stand:visible').get_by_text(f'Stufe {n}',exact=True).click()
      item['sicht']=startbild(p,t,probe)
      if good and bilder:p.screenshot(path=out/(key+'-vor.png'))
      item['urteil']=exercise(p,t,good,img,item.setdefault('folgebilder',[]))
      if not good and bilder:
       # Die richtige Zahl und die native Erklärung blenden nacheinander ein.
       p.evaluate("""() => Promise.race([Promise.allSettled(document.getAnimations().filter(a=>a.effect?.getTiming().iterations!==Infinity).map(a=>a.finished)), new Promise(resolve=>setTimeout(resolve,900))])""")
       p.wait_for_timeout(90)
       p.screenshot(path=out/(key+'-offen.png'))
      pruefsicht(item['sicht'])
      item['ok']=True
     except Exception as e:
      item['fehler']=str(e)[:190] or traceback.format_exc()[-200:]
      p.screenshot(path=out/(key+'-fehler.png'))
     s['versuche'].append(item);s['seitenfehler']=list(errors)
     (out/'bericht.json').write_text(json.dumps(s,ensure_ascii=False,indent=2))
     print(key,item.get('fehler','OK'),flush=True)
   p.close()
  b.close()
 if errors or not s['versuche'] or not all(x['ok'] for x in s['versuche']):sys.exit(1)
if __name__=='__main__':main()
