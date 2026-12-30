"""Kaltstart und Navigation in der vollständigen lokalen Originalvorlage. Kein Pauschalurteil zur Wertung."""
import json,shutil,argparse,hashlib,time
from pathlib import Path
from playwright.sync_api import sync_playwright
from pruefen import read,validate,tree
def sicht(p):
    z=p.evaluate(Path(__file__).with_name('sichtfeld.js').read_text())
    if not z.get('bereiche',0) or any(z[k] for k in z if k!='bereiche'):raise ValueError('Sichtfeld '+str(z)[:170])
    return z
def pruefen(browser,html,folge,w,farbe,ordner):
    h={320:620,390:784,1280:900}[w]
    p=browser.new_page(viewport=dict(width=w,height=h),color_scheme=farbe,has_touch=w<600,locale='de-DE')
    p.set_default_timeout(12000)
    p.add_init_script(path=Path(__file__).with_name('beschriftung.js'))
    protokoll=dict(breite=w,thema=farbe,seitenfehler=[],wechsler=[],geblockt=[],ok=False)
    p.on('pageerror',lambda e:protokoll['seitenfehler'].append(str(e)[:120]))
    def route(r):
        if r.request.url=='http://localhost/einstieg':
            r.fulfill(body=html,content_type='text/html')
        else:
            protokoll['geblockt'].append(r.request.resource_type);r.abort()
    p.route('**/*',route)
    try:
        start=time.monotonic()
        p.goto('http://localhost/einstieg',timeout=45000)
        for nr,f in enumerate(folge,1):
            if nr>1:
                start=time.monotonic()
                p.locator('.pruefseite-stand:visible').get_by_text('›',exact=True).click()
            p.locator('[data-fragment-player]').first.wait_for(state='visible')
            p.wait_for_function('id=>Array.from(document.querySelectorAll("[data-fragment-player]")).some(e=>e.getAttribute("data-fragment-player")===id)',arg=f['id'])
            p.evaluate('document.fonts.ready.then(()=>true)')
            item=dict(id=f['id'],shell=f['shell'])
            protokoll['wechsler'].append(item)
            if f['shell']=='app':
                from player import wait_frame
                frame=wait_frame(p)
                item['regler']=frame.evaluate("plus.inputs.map(i=>i.id)")
                if item['regler']!=[q['id'] for q in f['inputs']]:raise ValueError('Falsche Regler beim Start')
                if not frame.evaluate("plus.live&&!plus.open&&plus.inputs.every(i=>!plus.result(i.id))"):raise ValueError('Kein offener Versuch')
                p.wait_for_timeout(450)
                item['schrift']=frame.evaluate('()=>window.__swpSchrift()')
                if item['schrift']['fehler']:raise ValueError(str(item['schrift']['fehler']))
            else:
                p.wait_for_timeout(520)
                item['sicht']=sicht(p)
                if f.get('material') and any(v.get('show')=='image' for v in f['material']):
                    p.wait_for_function("() => [...document.querySelectorAll('[data-fragment-player] img')].some(i=>i.complete&&i.naturalWidth&&i.offsetWidth)")
            item['dauerMs']=round((time.monotonic()-start)*1000)
            p.screenshot(path=ordner/(str(nr)+'.png'))
        protokoll['ok']=not(protokoll['seitenfehler'] or protokoll['geblockt'])
    except Exception as e:
        protokoll['fehler']=str(e)[:200]
        try:p.screenshot(path=ordner/'abbruch.png',timeout=4500)
        except Exception:pass
    finally:p.close()
    return protokoll
def main():
    q=argparse.ArgumentParser(description=__doc__)
    q.add_argument('paket',type=Path);q.add_argument('player',type=Path);q.add_argument('ziel',type=Path)
    q.add_argument('--breiten',nargs='+',type=int,choices=[320,390,1280],default=[320,390])
    q.add_argument('--thema',choices=['dark','light'],default='dark')
    q.add_argument('--anfang',type=int,default=2)
    a=q.parse_args()
    paket=read(a.paket);validate(paket)
    s=a.player.read_text()
    if s.count('id="paket">null')!=1:raise ValueError('Originalvorlage prüfen')
    ids=[k for c in tree(paket.get('sections',[])) for k in c.get('fragments',[])]
    objekte={f['id']:f for f in paket['fragments']}
    if not ids:ids=list(objekte)
    if a.anfang<1 or a.anfang>len(ids):raise ValueError('Anzahl der Aufgaben am Anfang prüfen')
    folge=[objekte[k] for k in ids[:a.anfang]]
    html=s.replace('id="paket">null','id="paket">'+json.dumps(paket,ensure_ascii=False).replace('<',r'\u003c'))
    protokoll={'sha256':hashlib.sha256(a.paket.read_bytes()).hexdigest(),'player':hashlib.sha256(a.player.read_bytes()).hexdigest(),'kaltstart':[]}
    a.ziel.mkdir(parents=True,exist_ok=False)
    with sync_playwright() as pw:
        b=pw.chromium.launch(executable_path=shutil.which('chromium'))
        for nr,w in enumerate(a.breiten,1):
            d=a.ziel/(str(nr)+'-'+str(w));d.mkdir()
            r=pruefen(b,html,folge,w,a.thema,d)
            protokoll['kaltstart'].append(r)
            (a.ziel/'einstieg.json').write_text(json.dumps(protokoll,ensure_ascii=False,indent=2))
            print(nr,w,r['ok'],r.get('fehler',''),flush=True)
        b.close()
    if not all(r['ok'] for r in protokoll['kaltstart']):raise SystemExit(1)
if __name__=='__main__':main()
