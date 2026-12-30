"""Kennungen eines neuen Abschnitts vor der teuren Darstellung mit dem vorhandenen Band abgleichen."""
from pathlib import Path
import argparse,json
from pruefen import validate,read
from delta import index,abhaengig

def gruppen(pfad):
 p=read(pfad)
 validate(p)
 return p

def gliederung(p):
 def rek(liste,eltern):
  for s in liste:
   schluessel=s['id']
   yield schluessel,(eltern,s.get('title',''))
   yield from rek(s.get('sections',[]),eltern+(schluessel,))
 return dict(rek(p.get('sections',[]),()))

def plan(alt,neu,ersetzen=()):
 validate(alt);validate(neu)
 if alt['id']!=neu['id']or alt['title']!=neu['title']:raise ValueError('Nur Abschnitte desselben Bands vergleichen.')
 a,b=[index(p['fragments'])for p in (alt,neu)]
 x,y=[index(p.get('assets',[]))for p in (alt,neu)]
 g,h=gliederung(alt),gliederung(neu)
 treffen=a.keys()&b.keys()
 anders={k for k in treffen if a[k]!=b[k]}
 erlaubt=set(ersetzen)
 fehler=[]
 def melde(grund,z):
  if z:fehler.append(dict(grund=grund,ids=sorted(z)))
 melde('Neue Aufgabe hat eine bereits belegte Kennung',anders-erlaubt)
 melde('Als Ersatz markiert, aber keine geänderte bestehende Aufgabe',erlaubt-anders)
 melde('Kapitel hat anderen Titel oder anderen Elternpfad',{k for k in g.keys()&h.keys()if g[k]!=h[k]})
 melde('Gleiches Medium verweist auf unterschiedliche Daten oder Belege',{k for k in x.keys()&y.keys()if x[k]!=y[k]})
 gemeinsam=x.keys()|y.keys()
 for f in b.values():
  refs,_=abhaengig(f,gemeinsam)
  melde('Im Abschnitt fehlende Medien von '+f['id'],refs-y.keys())
 return dict(ok=not fehler,konflikte=fehler,neueAufgaben=sorted(b.keys()-a.keys()),gleicheAufgaben=sorted(treffen-anders),
  ersatz=sorted(anders&erlaubt),neueMedien=sorted(y.keys()-x.keys()),neueKapitel=sorted(h.keys()-g.keys()),
  hinweis='Strukturvergleich von zwei lokalen Ständen. Keine Freigabe und kein Schreibzugriff.')
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__)
 p.add_argument('bestand',type=Path);p.add_argument('abschnitt',type=Path)
 p.add_argument('--ersetzen',nargs='+',default=[],metavar='ID',help='Bekannte, absichtlich geänderte Aufgaben. Ohne Angabe werden abweichende Dubletten beanstandet.')
 a=p.parse_args()
 ergebnis=plan(gruppen(a.bestand),gruppen(a.abschnitt),a.ersetzen)
 print(json.dumps(ergebnis,ensure_ascii=False,indent=2))
 if not ergebnis['ok']:raise SystemExit(1)
