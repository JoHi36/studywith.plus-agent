"""Eine lokale PubChem-3D-Struktur lesen. Nur den überprüften Zahlenteil weiterverwenden."""
from collections import Counter
import hashlib,math,re
from messband import fordere,wort

def _zahl(text,art='Index'):
 fordere(re.fullmatch(r' *[0-9]{1,3}',text) is not None,art+' muss ganzzahlig sein.')
 return int(text)

def _ort(t):
 fordere(re.fullmatch(r' *-?[0-9]{1,2}\.[0-9]{4}',t) is not None,'Vier Nachkommastellen pro Koordinate erwartet.')
 v=float(t)
 fordere(-80<=v<=80,'Koordinate außerhalb des Arbeitsbereichs.')
 return v

def lesen(rohdaten,*,sha256,cid,formel):
 """Nur einzelne neutrale, geschlossenschalige Modelle mit explizitem Wasserstoff."""
 fordere(type(rohdaten)==bytes and 220<=len(rohdaten)<=200000,'Eine kleine SDF-Datei als Bytes angeben.')
 fordere(type(sha256)==str and hashlib.sha256(rohdaten).hexdigest()==sha256,'Prüfsumme der Ausgangsdatei stimmt nicht.')
 fordere(type(cid)==int and 0<cid<10**10 and type(formel)==str and 1<=len(formel)<=60,'CID und Summenformel angeben.')
 fordere(all(v in (10,13)or 32<=v<127 for v in rohdaten),'Nur ASCII und Zeilenenden zulässig.')
 zeilen=rohdaten.decode('ascii').replace('\r\n','\n').split('\n')
 if zeilen[-1]=='':zeilen.pop()
 fordere(10<len(zeilen)<=6000 and max(map(len,zeilen))<=4096 and '\r'not in ''.join(zeilen),'Zeilenaufbau prüfen.')
 fordere(zeilen.count('$$$$')==1 and zeilen[-1]=='$$$$' and zeilen[0]==str(cid),'Genau ein Datensatz mit der richtigen CID erforderlich.')
 fordere(zeilen[1].rstrip().endswith('3D') and not zeilen[2].strip(),'3D-Eintrag mit leerer Kommentarzeile erforderlich.')
 z=zeilen[3]
 fordere(re.fullmatch(r'  0     [01]  0  0  0  0  0999 V2000',z[6:]) is not None,'Standardzählzeile V2000 erwartet.')
 n,m=_zahl(z[:3]),_zahl(z[3:6])
 ende=4+n+m
 fordere(3<=n<=180 and n-1<=m<=220 and ende<len(zeilen)-6 and zeilen[ende]=='M  END' and zeilen.count('M  END')==1,'Atom-, Bindungs- oder Eigenschaftsblock prüfen.')
 def datenfeld(art):
  schluessel='> <PUBCHEM_'+art+'>'
  fordere(zeilen.count(schluessel)==1 and zeilen.index(schluessel)>ende,'Eindeutiges Pflichtfeld fehlt.')
  a=zeilen.index(schluessel)+1
  fordere(''in zeilen[a:],'Unvollständiges Datenfeld.')
  return zeilen[a:zeilen.index('',a)]
 fordere(datenfeld('COMPOUND_CID')==[str(cid)]and datenfeld('COORDINATE_TYPE')==['2','5','10'],'PubChem-CID oder 3D-Koordinatentyp stimmt nicht.')
 valenz={'C':(4,),'H':(1,),'N':(3,),'O':(2,),'F':(1,),'Cl':(1,),'Br':(1,),'I':(1,),'S':(2,4,6),'P':(3,5)}
 atome=[];stereozentren=[];keile=[];chiral=z[14]=='1'
 for z in zeilen[4:4+n]:
  fordere(len(z)==69 and z[30]==' ' and z[31:34].strip()in valenz,'Kein unterstütztes Element oder Atomformat.')
  rest=z[34:].split()
  fordere(len(rest)==12 and rest[:2]==['0','0'] and rest[2]in ('0','1','2') and set(rest[3:])=={'0'},'Keine Ladungen, Isotopenangaben oder Sondermerkmale.')
  if rest[2]!='0':stereozentren.append([len(atome),int(rest[2])])
  atome.append([z[31:34].strip()]+[_ort(z[a:a+10])for a in (0,10,20)])
 counts=Counter(a[0]for a in atome)
 fordere(2<=n-counts['H']<=64 and counts['C']>0,'Zwei bis 64 Schweratome mit Kohlenstoff erwartet.')
 hill=''.join(e+(str(counts[e])if counts[e]>1 else '')for e in ['C','H']+sorted(set(counts)-{'C','H'})if counts[e])
 fordere(formel==hill,'Summenformel oder Zahl expliziter Wasserstoffatome prüfen.')
 graph=[{}for _ in atome];bindungen=[]
 for z in zeilen[4+n:ende]:
  fordere(len(z)==21 and z[9:].split()in (['0']*4,['1','0','0','0'],['6','0','0','0']),'Unerwartete Bindungsdaten.')
  a,b,w=[_zahl(z[j:j+3])for j in (0,3,6)]
  i,j=a-1,b-1
  fordere(0<=i<n and 0<=j<n and i!=j and w in (1,2,3)and j not in graph[i],'Bindungsordnung, Enden oder Dubletten prüfen.')
  if z[9:].split()[0]!='0':
   fordere(w==1,'Nur einfache Bindungen mit Keilmarkierung verarbeiten.')
   keile.append([i,j,int(z[9:].split()[0])])
  graph[i][j]=graph[j][i]=w
  bindungen.append([i,j,w])
 for i,(e,*xyz)in enumerate(atome):
  fordere(sum(graph[i].values())in valenz[e],'Valenz oder explizite H-Zahl unplausibel.')
  for j in range(i):
   a=math.dist(xyz,atome[j][1:])
   h='H'in (e,atome[j][0])
   fordere((.72<=a<=1.67 if h else .98<=a<=2.4) if j in graph[i] else a>=(.63 if h else 1.0),'Abstand oder Doppellage prüfen.')
 seen={0};rest=[0]
 while rest:
  for i in graph[rest.pop()]:
   if i not in seen:seen.add(i);rest.append(i)
 fordere(len(seen)==n,'Nur ein zusammenhängendes Molekül zulässig.')
 return dict(atome=atome,bindungen=bindungen,chiral=chiral,stereomarken=stereozentren,keile=keile,schwer=[i for i,t in enumerate(atome)if t[0]!='H'],cid=cid,formel=hill,sha256=sha256)

def modell(rohdaten,*,sha256,cid,formel,beschreibung):
 """Ausschnitt ohne H für molekuel, atomziel oder baugruppe. Indizes beziehen sich auf das Ergebnis."""
 from molekuel import struktur
 wort(beschreibung,210)
 q=lesen(rohdaten,sha256=sha256,cid=cid,formel=formel)
 ids=q['schwer'];nr={v:k for k,v in enumerate(ids)}
 d=dict(atome=[q['atome'][i]for i in ids],bindungen=[[nr[i],nr[j],w]for i,j,w in q['bindungen']if i in nr and j in nr],blick=None,beschreibung=beschreibung)
 struktur(d)
 return d
