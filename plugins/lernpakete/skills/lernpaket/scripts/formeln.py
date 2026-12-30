"""Sichtbare Rechenaufgaben des Originalplayers, mit unabhängigem Lösungsansatz pro Kennung.
Kein eval und keine Ausführung von Text aus dem Paket. Die Testdatei enthält je ID
{"folge":["U","t","R"],"rechnung":"U * (U / R) * t"} in den ausgegebenen Einheiten.
Vor einer Neuanwendung bei anderen Formaten Sichtkontrolle und Anpassung der Zuordnung.
"""
from pathlib import Path
import math,ast,operator,json,re,argparse,hashlib,shutil,traceback
from grundformen import read,userpage,sync_playwright
def wert(f,vars):
 ops={ast.Add:operator.add,ast.Sub:operator.sub,ast.Mult:operator.mul,ast.Div:operator.truediv,ast.Pow:operator.pow}
 fun={'sqrt':math.sqrt,'log':math.log10,'ln':math.log,'exp':math.exp}
 def run(x):
  if type(x)==ast.Constant and type(x.value) in (float,int):return float(x.value)
  if type(x)==ast.Name:return float(vars[x.id])
  if type(x)==ast.UnaryOp and type(x.op)==ast.USub:return -run(x.operand)
  if type(x)==ast.BinOp and type(x.op) in ops:return ops[type(x.op)](run(x.left),run(x.right))
  if type(x)==ast.Call and type(x.func)==ast.Name and x.func.id in fun and len(x.args)==1 and not x.keywords:return fun[x.func.id](run(x.args[0]))
  raise ValueError('Rechenansatz benötigt eine unabhängige Prüfung')
 if len(f)>202:raise ValueError('Rechenansatz zu lang')
 z=run(ast.parse(f,mode='eval').body)
 if not math.isfinite(z):raise ValueError('Unbestimmtes Ergebnis')
 return z
def numbers(pg,t):
 def compact(s):return ' '.join(s.replace('−','-').split())
 parts=re.split(r'\[([^\[\]]+)\]',t['question'])
 units={v['name']:v.get('unit','') for v in t['variables']}
 pat=''
 for i,z in enumerate(parts):
  if i%2:pat+=r'(-?\d+(?:[,.]\d+)?)\s*'+re.escape(compact(units[z]))
  else:pat+=re.escape(compact(z))
 pat=pat.replace(r'\ ',r'\s*')
 m=re.search(pat,compact(pg.locator('body').inner_text()).replace('\u00ad','').replace(' ',''))
 if not m:raise AssertionError(('Zahlen in Fragestellung prüfen',pg.locator('body').inner_text()[:227]))
 vals=dict(zip(parts[1::2],[float(v.replace(',','.')) for v in m.groups()]))
 if set(vals)!=set(units):raise AssertionError('Nicht alle Variablen in der Frage angegeben.')
 for v in t['variables']:
  if not v['from']-1e-7<=vals[v['name']]<=v['to']+1e-7: raise AssertionError('Wertebereich überschritten')
 return vals
def gitter(t):
 # Die Auswertung einzelner Slots kann nur den Zahlenwert berücksichtigen.
 # Bei zwei Größen mit verschiedenen Einheiten keine gleichen Werte ziehen lassen.
 seen={}
 for v in t['variables']:
  if not v.get('step'):continue
  count=round((v['to']-v['from'])/v['step'])+1
  if count<=0 or count>10000:raise ValueError('Variablengitter separat prüfen.')
  for i in range(count):
   key=round(v['from']+i*v['step'],10)
   if key in seen and seen[key].get('unit')!=v.get('unit'):raise ValueError((t['id'],'Zahlenwert bei verschiedenen Einheiten',key))
   seen[key]=v
def play(pg,t,plan,ok):
 vals=numbers(pg,t);expected=wert(plan['rechnung'],vals)
 if pg.locator('button.ds-gap.is-slot').count():
  order=plan['folge'][:]
  slots=pg.locator('button.ds-gap.is-slot')
  if len(order)!=slots.count():raise AssertionError(('Stellen im Ausdruck',slots.all_text_contents()))
  units={v['name']:v.get('unit','') for v in t['variables']}
  if not ok:order[0],order[1]=order[1],order[0]
  for i,key in enumerate(order):
   items=pg.locator('button.ds-thing')
   opts=[''.join(a.split()).replace('−','-') for a in items.all_text_contents()]
   unit=''.join(units[key].split())
   label=lambda x:x[:-len(unit)] if unit else x
   hits=[j for j,x in enumerate(opts) if x.endswith(unit) and re.fullmatch(r'-?\d+([,.]\d+)?',label(x)) and abs(float(label(x).replace(',','.'))-vals[key])<.0000001]
   if len(hits)!=1: raise AssertionError(('Antworten nicht eindeutig',opts,unit,key))
   slots.nth(i).click()
   items.nth(hits[0]).click()
   pg.wait_for_timeout(56)
  mode='Stellen'
 else:
  key=pg.locator('input.ds-input')
  if key.count()!=1:raise AssertionError('Kein eindeutiges Feld für das Ergebnis.')
  answer=expected if ok else -abs(expected)*3-91 if expected>=0 else abs(expected)*3+91
  key.fill(('{:.10f}'.format(answer)).rstrip('0').rstrip('.').replace('.',','))
  mode='Ergebnis'
 pg.wait_for_timeout(114)
 if not pg.locator('.ds-rate.is-next').count():pg.locator('.ds-rate.is-flip:not(.is-next)').last.click(timeout=1700)
 pg.locator('.ds-rate.is-next').last.wait_for(state='visible',timeout=1950)
 ver=pg.locator('.ds-answer-verdict').first.get_attribute('aria-label',timeout=1050)
 if 'Bewertung ändern' not in ver or ver.lower().startswith('gewusst')!=ok:raise AssertionError(('Wertung prüfen',mode,ver,vals,expected))
 return {'modusFormel':mode,'zahlen':vals,'ergebnis':expected,'urteil':ver}
def main():
 a=argparse.ArgumentParser()
 for k in ['paket','vorlage','vergleich','ziel']:a.add_argument(k,type=Path)
 a.add_argument('--breite',type=int,choices=[320,390,1280])
 a.add_argument('--thema',choices=['dark','light'])
 args=a.parse_args();plan=read(args.vergleich)
 inp=read(args.paket)
 ids=[f['id'] for f in inp['fragments'] if f.get('formula')]
 for t in inp['fragments']:
  if t.get('formula'):gitter(t)
 assert ids and set(ids)==set(plan),'Vergleichsrechnung für jede Formel angeben'
 mv=hashlib.sha256(args.paket.read_bytes()).hexdigest()
 tmpl=args.vorlage.read_text();probe=Path(__file__).with_name('sichtfeld.js').read_text()
 bad=0
 with sync_playwright() as pw:
  b=pw.chromium.launch(executable_path=shutil.which('chromium'))
  for w in ([args.breite] if args.breite else [320,390,1280]):
   for theme in ([args.thema] if args.thema else ['dark','light']):
    out=args.ziel/(str(w)+'-'+theme);out.mkdir(parents=True,exist_ok=True)
    rep={'sha256':mv,'vergleich':hashlib.sha256(args.vergleich.read_bytes()).hexdigest(),'breite':w,'thema':theme,'versuche':[],'seitenfehler':[]}
    for ok in [True,False]:
     pg,tasks=userpage(b,args.paket,tmpl,ids,w,{320:620,390:784,1280:900}[w],theme,rep['seitenfehler'])
     for i,t in enumerate(tasks):
      if i:pg.locator('.pruefseite-stand:visible').get_by_text('›',exact=True).click();pg.wait_for_timeout(190)
      for n in [2,3,1]:
       row={'id':t['id'],'stufe':n,'richtig':ok,'ok':False};key=t['id']+'-'+str(n)+'-'+('gut' if ok else 'falsch')
       try:
        pg.locator('.pruefseite-stand:visible').get_by_text(f'Stufe {n}',exact=True).click();pg.wait_for_timeout(355)
        m=pg.evaluate(probe);row['sicht']=m
        if ok:pg.screenshot(path=out/(key+'-vor.png'))
        row.update(play(pg,t,plan[t['id']],ok))
        if not ok:pg.screenshot(path=out/(key+'-offen.png'))
        if not m['bereiche'] or any(m[j] for j in m if j!='bereiche'):raise AssertionError('Sichtbefund '+str(m)[:210])
        row['ok']=True
       except Exception as e:
        bad+=1;row['fehler']=str(e)[:250] or traceback.format_exc()[-200:]
        pg.screenshot(path=out/(key+'-fehler.png'))
       print(out.name,key,row.get('fehler',row.get('modusFormel','')+' OK'),flush=True)
       rep['versuche'].append(row)
       (out/'bericht.json').write_text(json.dumps(rep,ensure_ascii=False,indent=2))
     pg.close()
    if rep['seitenfehler']:bad+=1
  b.close()
 raise SystemExit(1 if bad else 0)
if __name__=='__main__':main()
