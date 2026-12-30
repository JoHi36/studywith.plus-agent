"""Prüfung lokaler 3D-Koordinaten gegen eine zweite PubChem-Antwort. Keine Netzaufrufe."""
from hashlib import sha256
import json,re,math
from messband import fordere
from pubchem import lesen

def _objekt(z):
 d=dict(z)
 fordere(len(d)==len(z),'Ein Eigenschaftsfeld kommt mehrfach vor.')
 return d

def _identitaet(d,cid):
 fordere(type(d)==bytes and 50<=len(d)<=12288,'Genau eine kleine PubChem-Eigenschaftsantwort nötig.')
 try:t=json.loads(d.decode('utf-8'),object_pairs_hook=_objekt,parse_constant=lambda k:fordere(False,'Ungültige Zahl.'))
 except (RecursionError,ValueError) as e:raise ValueError('Ungültiger Eigenschaftsdatensatz.')from e
 fordere(type(t)==dict and set(t)=={'PropertyTable'},'Nur PropertyTable zulässig.')
 r=t['PropertyTable']
 fordere(type(r)==dict and set(r)=={'Properties'} and type(r['Properties'])==list and len(r['Properties'])==1,'Eine Eigenschaftszeile erwartet.')
 p=r['Properties'][0]
 fordere(type(p)==dict and set(p)in ({'CID','MolecularFormula','InChIKey'},{'CID','MolecularFormula','InChIKey','IUPACName'}),'Felder der Eigenschaftsantwort prüfen.')
 fordere(type(p['CID'])==int and p['CID']==cid and type(cid)==int and 0<cid<10**10,'CID stimmt nicht überein.')
 f=p['MolecularFormula'];k=p['InChIKey']
 fordere(type(f)==str and bool(re.fullmatch('[A-Za-z0-9]{1,60}',f)) and type(k)==str and bool(re.fullmatch('[A-Z]{14}-[A-Z]{10}-[A-Z]',k)), 'Summenformel oder InChIKey ungültig.')
 if 'IUPACName' in p:fordere(type(p['IUPACName'])==str and 1<=len(p['IUPACName'])<=2400 and p['IUPACName'].isprintable(),'Namensfeld prüfen.')
 return f,k

def abgleich(sdf,eigenschaften,*,cid,sdf_sha256,json_sha256):
 """Für eindeutige unveränderte SDF- und Eigenschaftsantworten. Keine Textübernahme in Aufgaben."""
 fordere(type(eigenschaften)==bytes and len(eigenschaften)<=12288 and type(json_sha256)==str and sha256(eigenschaften).hexdigest()==json_sha256,'Prüfsumme der Eigenschaftsantwort stimmt nicht.')
 f,k=_identitaet(eigenschaften,cid)
 q=lesen(sdf,cid=cid,sha256=sdf_sha256,formel=f)
 from rdkit import Chem
 from rdkit.Chem.rdMolDescriptors import CalcMolFormula
 # Kein beliebiger SDF-Anhang im zweiten Leser. Die Atom- und Bindungszeilen wurden bereits einzeln geprüft.
 block='\n'.join(sdf.decode('ascii').splitlines()[:5+len(q['atome'])+len(q['bindungen'])])+'\n'
 m=Chem.MolFromMolBlock(block,sanitize=True,removeHs=False,strictParsing=True)
 fordere(m is not None and m.GetNumConformers()==1 and m.GetConformer().Is3D(),'Unabhängiger Leser erkennt kein 3D-Molekül.')
 fordere(m.GetNumAtoms()==len(q['atome'])and m.GetNumBonds()==len(q['bindungen']) and CalcMolFormula(m)==f,'Atomzahl, Summenformel oder Bindungszahl weicht ab.')
 for i,(sym,*xyz)in enumerate(q['atome']):
  a=m.GetAtomWithIdx(i)
  fordere(a.GetSymbol()==sym and a.GetFormalCharge()==0 and a.GetNumRadicalElectrons()==0 and math.dist(m.GetConformer().GetAtomPosition(i),xyz)<1e-8,'Atom, Ladung oder Koordinate weicht ab.')
 for i,j,w in q['bindungen']:
  b=m.GetBondBetweenAtoms(i,j)
  fordere(b is not None and (w==b.GetBondTypeAsDouble()or b.GetIsAromatic()and w in (1,2)),'Bindungsgraph oder Bindungsordnung weicht ab.')
 fordere(Chem.MolToInchiKey(m)==k,'InChIKey widerspricht der Moldatei oder die angegebene Stereochemie ist unbestimmt.')
 t=Chem.Mol(m)
 Chem.RemoveStereochemistry(t)
 Chem.AssignStereochemistryFrom3D(t,confId=0,replaceExistingTags=True)
 fordere(Chem.MolToInchiKey(t)==k,'Die aus den räumlichen Koordinaten bestimmte Identität ist unvereinbar mit der Stoffangabe.')
 return dict(cid=cid,formel=f,InChIKey=k,sdf_sha256=sdf_sha256,json_sha256=json_sha256,atome=m.GetNumAtoms(),bindungen=m.GetNumBonds(),rdkit=Chem.rdBase.rdkitVersion)
