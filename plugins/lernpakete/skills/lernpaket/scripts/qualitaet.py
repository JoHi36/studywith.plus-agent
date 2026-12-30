"""Prüft native Lernpakete lokal, ganz ohne Netz oder Schreibzugriff auf Studywith.plus."""
from pathlib import Path
import sys, json, base64, re, hashlib, argparse
import xml.etree.ElementTree as ET
import unicodedata
from pruefen import validate, read, tree
from bildmass import pruefe_bilder
def antwortpfad(code):
    """Prüft die Verdrahtung des mitgelieferten Antwortbild-Musters, ohne das Aufgabenprogramm zu starten."""
    if not all(w in code for w in ('bildstand','modellAntwort','antwortbild','mustertext')):return None
    if not re.search(r'\bbildstand\s*=\s*antwortbild\s*\(\s*plus\s*,\s*bildstand\s*\)',code):return None
    # Nur den Standardadapter mit eindeutigem Initialzustand prüfen. Andere Anschlüsse im echten Player testen.
    if not re.search(r'\b(?:let|var)\s+bildstand\s*=\s*null\b',code):return None
    if not re.search(r'\bfunction\s+modellAntwort\s*\(\s*\)',code):return None
    if len(re.findall(r'\bmustertext\s*\(',code))<2:return None
    if len(re.findall(r'\bmodellAntwort\s*\(',code))<2:
        return 'Das Antwortbild wird gezeichnet, aber modellAntwort() wird außer in der Definition nirgends aufgerufen. In sync() auch vor dem Aufdecken initialisieren.'
    return None

def field(s):
    try:return float(str(s).strip().rstrip('%'))
    except (ValueError,TypeError):return None
def blocked(svg):
    vb=svg.get('viewBox','').split()
    if len(vb)!=4:return False
    width,height=map(float,vb[-2:])
    for e in svg.iter():
        if e.tag.split('}')[-1] != 'rect' or e.get('fill') in ('transparent','none') or e.get('opacity')=='0':continue
        if e.get('x','0') not in ('0','0%') or e.get('y','0') not in ('0','0%'):continue
        if all((field(e.get(k)) or 0) >= .975*(100 if e.get(k,'').endswith('%') else full) for k,full in [('width',width),('height',height)]):return True
    return False
def saetze(text):
    kurz=re.sub(r'\b(?:Dr|Prof|Nr|Abb|ca|etc|Bsp|bzw|ggf|inkl|lat|Mm|Nn|Aa|Vv|Ligg|Lig|Rr|R|Gll|Gl|M|N|A|V|z|B|d|h|u|a|o|i|e)\.(?=\s+\S)',lambda m:m.group(0)[:-1],text)
    kurz=re.sub(r'(?m)^\s*(?:\d+[.]|[-•])\s+','',kurz.strip())
    return len([s for s in re.split(r'[.!?]+[“”»"’)]*(?:\s+|$)',kurz) if s.strip()])
def kontakt(x,breite):
    """Erreichbare Rasterwerte und die Toleranz als tatsächliche Strecke am Regler."""
    lo,hi,st=x['min'],x['max'],x.get('step',1)
    if st<=0 or hi<=lo:return 'ungültiger Wertebereich'
    ziel=x.get('expected',x.get('example'))
    if ziel is None:return 'kein Beispiel oder Zielwert'
    diff=(ziel-lo)/st
    if abs(diff-round(diff))>1.e-5:return 'der Sollwert liegt zwischen den Stufen des Reglers'
    if abs((hi-lo)/st-round((hi-lo)/st))>1.e-5:return 'das obere Ende liegt außerhalb des Schrittgitters'
    platz=max(1,breite-22)
    umgebung=int((x.get('tolerance',0)+1.e-8)/st)
    raster=round((hi-lo)/st)
    bereich=min(raster,round(diff)+umgebung)-max(0,round(diff)-umgebung)+1
    span=platz*bereich/raster
    if span<1:return 'Trefferbereich unter einem CSS-Pixel. Schrittweite, Toleranz oder die Messmethode ändern'
    return None
def reglerbreite(css,inputs,platz=268):
    """Vorabmaß für den nativen Reglerbereich, begrenzt auf bekannte, feste Raster."""
    if len(inputs)<2:return platz
    css=re.sub(r'/\*.*?\*/','',css,flags=re.S)
    muster=r'(?:^|[}\s])#regler\s*\{([^{}]*)\}'
    for block in re.findall(muster,css,flags=re.I):
        stil={k.strip().lower():v.strip().lower() for k,v in (s.split(':',1) for s in block.split(';') if ':' in s)}
        if stil.get('display')!='grid':continue
        spalten=re.sub(r'\s+','',stil.get('grid-template-columns',''))
        m=re.fullmatch(r'repeat\(([23]),(?:minmax\(0,1fr\)|1fr)\)',spalten)
        count=int(m.group(1)) if m else {'1fr1fr':2,'1fr1fr1fr':3}.get(spalten)
        if not count:continue
        zeile=stil.get('column-gap') or stil.get('gap') or '0'
        abstand=re.fullmatch(r'(\d+(?:\.\d+)?)px',zeile.split()[-1])
        if not abstand and zeile!='0':continue
        span=float(abstand.group(1)) if abstand else 0
        return max(1,int((platz-(count-1)*span)/count))
    return platz
def kurvenfehler(c):
    import math
    def zahl(z):return type(z) in (float,int) and math.isfinite(z)
    if not isinstance(c,dict):return 'Verlauf als Objekt angeben'
    for k in ('x','y'):
        a=c.get(k)
        if not isinstance(a,dict) or not all(zahl(a.get(n)) for n in ('from','to')) or a['from']>=a['to']:return 'Ungültige Achse '+k
    v=c.get('values')
    if not isinstance(v,list) or not 5<=len(v)<=25 or not all(zahl(z) for z in v):return 'Fünf bis 25 endliche Zahlen in gleichmäßigen Abständen nötig'
    y=c['y']
    if min(v)<y['from'] or max(v)>y['to']:return 'Verlauf außerhalb der y-Achse'
    if 4*(max(v)-min(v))<y['to']-y['from']:return 'Verlauf nutzt weniger als ein Viertel der y-Achse'

def eindeutige_paare(stufe):
    """Prüft die getrennt angezeigten Spalten. SI-Präfixe, Hochstellungen und Großschreibung bleiben erhalten."""
    if stufe.get('form')!='pairs' or not isinstance(stufe.get('pairs'),list):return []
    def norm(x):
        if isinstance(x,str):
            label=re.sub('[\u00ad\u200b\u2060\ufeff]','',unicodedata.normalize('NFC',x))
            return ('Text',' '.join(label.split()))
        if isinstance(x,dict):
            if isinstance(x.get('asset'),str) and not x.get('text') and not x.get('crop'):return ('Bild',x['asset'])
            if not x.get('asset') and isinstance(x.get('text'),str):return norm(x['text'])
        return None
    warn=[]
    for seite,ort in [('left','links'),('right','rechts')]:
        alle=[e.get(seite) for e in stufe['pairs'] if isinstance(e,dict)]
        if seite=='right' and isinstance(stufe.get('distractors'),list):alle+=stufe['distractors']
        werte=[norm(e) for e in alle];werte=[e for e in werte if e is not None]
        if len(set(werte))!=len(werte):
            warn.append('Zuordnung '+ort+' doppelt. Bei mehrmals zutreffendem Ziel eine Gruppenaufgabe verwenden oder die Paare eindeutig formulieren.')
    return warn

def audit(p):
    issues=[]
    try: validate(p)
    except Exception as e: issues.append('Struktur · '+str(e))
    kapitel=[i for c in tree(p.get('sections',[])) for i in c.get('fragments',[])]
    if kapitel and kapitel!=[f['id'] for f in p.get('fragments',[])]:
        issues.append('Reihenfolge der Fragmente und Kapitel vergleichen. Die Paketdatei und der online geladene Lernpfad können verschieden beginnen.')
    issues.extend(pruefe_bilder(p.get('assets',[])))
    for img in p.get('assets',[]):
        if img.get('type')!='image/svg+xml':continue
        try: dom=ET.fromstring(base64.b64decode(img['data'],validate=True))
        except Exception: issues.append(img['id']+' · SVG nicht lesbar');continue
        if blocked(dom):issues.append(img['id']+' · gezeichnete Vollfläche hinter der Abbildung')
        if not img.get('credit') or not img.get('alt'):issues.append(img['id']+' · Bildnachweis oder Alternativtext fehlt')
    for f in p.get('fragments',[]):
        stages=[f,*f.get('stufen',[])]
        if any(s.get('point') for s in stages):
            bild=f.get('image') or {}
            if bild.get('at')!='task' or not bild.get('asset'):issues.append(f['id']+' · gemeinsames Aufgabenbild für freie Marken fehlt')
            if not all(s.get('point') is True and s.get('shell')=='select' and s.get('targets') for s in stages):
                issues.append(f['id']+' · freie Bildmarken und andere Stufen trennen. Abdeckungen können die Ansicht verdecken.')
        kern=f.get('statement','').strip()
        erklaerung=f.get('explanation','').strip()
        if not kern or len(kern.split())>20 or saetze(kern)!=1:issues.append(f['id']+' · Kernaussage auf einen eigenständigen Satz mit höchstens 20 Wörtern prüfen')
        if not erklaerung or len(erklaerung.split())>60 or not 2<=saetze(erklaerung)<=4:issues.append(f['id']+' · Erklärung auf zwei bis vier Sätze und höchstens 60 Wörter prüfen')
        for i,k in enumerate(stages,1):
            for m in eindeutige_paare(k):issues.append(f['id']+' · '+str(i)+' · '+m)
            if 'course' in k:
                problem=kurvenfehler(k['course'])
                if problem:issues.append(f['id']+' · '+str(i)+' · '+problem)
        if not any(t.get('shell')=='app' for t in stages):continue
        if len(stages)!=3 or any(t.get('shell')!='app' for t in stages):issues.append(f['id']+' · drei vollständige Mini-App-Stufen nötig')
        if not f.get('statement') or not f.get('explanation'):issues.append(f['id']+' · Lernziel oder Erklärung fehlt')
        seen=set()
        aliases={}
        for i,k in enumerate(stages,1):
            if k.get('shell')!='app':continue
            def problem(m):issues.append(f['id']+' · '+str(i)+' · '+m)
            media=k.get('assets',{})
            if not isinstance(media,dict):problem('Medien als Zuordnung von Name zu Kennung angeben.');media={}
            for alias,medium in media.items():
                if aliases.setdefault(alias,medium)!=medium:problem('Medienname '+alias+' verweist in anderen Stufen auf ein anderes Bild. Pro Bild einen eigenen Namen verwenden.')
            code=k.get('app','')
            fehler=antwortpfad(code)
            if fehler:problem(fehler)
            styles='\n'.join(re.findall(r'<style\b[^>]*>(.*?)</style\s*>',code,re.S|re.I))
            norm=re.sub(r'\b[\d.,]+\b','…',k.get('question','').strip()).casefold()
            if norm in seen:problem('Stufe unterscheidet sich nur durch Zahlen')
            seen.add(norm)
            if re.search(r'#[0-9a-f]{3,8}\b|\b(?:rgba?|hsla?|oklch|oklab|lab|lch)\(|font-family\s*:',code,re.I):problem('Feste Farbe im Widget. Farben und Materialschattierung aus den Designtokens ableiten')
            if re.search(r'<\s*(button|select|textarea|input)\b|(?:createElement|make|elem|node|control|h)\s*\(\s*["\x27](input|button|select|textarea)["\x27]',code,re.I):problem('eigenes Standard-Bedienelement statt plus.control')
            if re.search(r'(?:^|[},])\s*(?:body|main|:root|#display|#answers|#stage|#canvas|\.panel|\.card|\.board|\.box|\.stage|canvas|svg)\b[^{}]*\{[^}]*(?:background(?:-color)?\s*:\s*(?!\s*(?:transparent|none))|border-radius\s*:)',styles,re.I):problem('Hintergrund oder Kartenrahmen prüfen')
            if re.search(r'\b(?:antworte|gib)\b.{0,30}\bA oder B\b',k.get('question',''),re.I):problem('Buchstabenabfrage statt Eingriff')
            if re.search(r'(?:^|[},])\s*(?:[^{}]*\s)?(?:button|input|select)\b(?!::-(?:webkit-slider|moz-range)-thumb)[^{}]*\{[^}]*(?:background|color|border-radius|hyphens)\s*:',styles,re.I):problem('eigene Formatierung für Standardfelder')
            if 'plus.on' not in code or ('plus.set' not in code and 'plus.control' not in code):problem('Eingriff und Zustandsbindung fehlen')
            if not k.get('solution','').strip():problem('Stufenspezifische Lösung fehlt')
            if not re.search(r'plus\.(?:open|result)\b|only-open',code):problem('Keine erkennbare Rückmeldung im Modell. Sichtbaren Lösungsschritt nach dem Aufdecken prüfen')
            for x in k.get('inputs',[]):
                if x['kind']=='number':
                    if 'plus.control' not in code:problem('Größe ohne natives Bedienelement')
                    v=x.get('expected',x.get('example'));lo=x.get('min');hi=x.get('max');st=x.get('step',1)
                    if None in [lo,hi,v] or st<=0 or not lo<=v<=hi:problem('Beispiel oder Ziel nicht erreichbar');continue
                    if abs(x.get('start',lo)-v)<=x.get('tolerance',0):problem('Startwert liegt schon im Zielbereich')
                    breite=reglerbreite(styles,k.get('inputs',[]))
                    hinweis=kontakt(x,breite)
                    if hinweis:problem(str(x.get('label',x['id']))+' · ca. '+str(breite)+' px · '+hinweis)
                if x['kind'] in ('choice','choices','order') and 'plus.control' not in code and 'plus.set' not in code:problem('Interaktion nicht angeschlossen')
    return issues
def belegte_bildmasse(p,old,problems):
    from anbau import bestaetigtes_bild,abhaengig,index
    altmasse=[]
    if old.get('id')!=p.get('id') or not old.get('id'):raise ValueError('Anderes Ursprungspaket')
    basis=index(old['fragments'])
    for r in p.get('assets',[]):
        if not bestaetigtes_bild(old,r):continue
        k=r['id']
        benutzt=[f['id'] for f in p['fragments'] if k in abhaengig(f,{k})[0]]
        if not benutzt or not all(i in basis and k in abhaengig(basis[i],{k})[0] for i in benutzt):continue
        for m in pruefe_bilder([r]):
            if m in problems and m.endswith('Pixel, längste Bildseite höchstens 1.200 Pixel'):
                problems.remove(m)
                altmasse.append(dict(befund=m,sha256=hashlib.sha256(base64.b64decode(r['data'],validate=True)).hexdigest(),altaufgaben=benutzt))
    return altmasse
def main():
    a=argparse.ArgumentParser()
    a.add_argument('paket',type=Path);a.add_argument('--vorher',type=Path)
    a.add_argument('--bestandsbilder',type=Path,help='Nur für Bearbeitungen unter alter ID. Abweichende Maße bereits vorhandener Bilder separat ausweisen.')
    opt=a.parse_args();p=read(opt.paket);problems=audit(p)
    altmasse=[]
    if opt.bestandsbilder:
        old=read(opt.bestandsbilder);old=old.get('paket',old)
        altmasse=belegte_bildmasse(p,old,problems)
    if opt.vorher:
        original=read(opt.vorher);old=original.get('paket',original)
        if old.get('id')!=p.get('id'):problems.append('Paketkennung abweichend')
        missing={x['id'] for x in old['fragments']}-{x['id'] for x in p['fragments']}
        if missing:problems.append('Aufgaben-IDs fehlen · '+', '.join(sorted(missing)))
    key=hashlib.sha256(opt.paket.read_bytes()).hexdigest()
    print(json.dumps(dict(datei=opt.paket.name,sha256=key,auffaelligkeiten=problems,abweichendeUnveraenderteBildmasse=altmasse,anzahl=len(problems),sichtpruefung='gesondert durchführen'),ensure_ascii=False,indent=2))
    if problems:sys.exit(1)
if __name__=='__main__':main()
