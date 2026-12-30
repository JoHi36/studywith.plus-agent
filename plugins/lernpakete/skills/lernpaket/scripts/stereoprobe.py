"""Optionale Offlineprüfung einer neutralen Einzelform. RDKit ist nur bei dieser Fachprobe nötig."""
import re
from molekuel import struktur,fordere

def kennung(stoff):
 from rdkit import Chem
 from rdkit.Chem import rdMolDescriptors
 from rdkit.Geometry import Point3D
 s=struktur(stoff)
 mol=Chem.RWMol()
 form=Chem.Conformer(len(s['atome']))
 form.Set3D(True)
 for i,(e,x,y,z) in enumerate(s['atome']):
  mol.AddAtom(Chem.Atom(e))
  form.SetAtomPosition(i,Point3D(x,y,z))
 formen=[None,Chem.BondType.SINGLE,Chem.BondType.DOUBLE,Chem.BondType.TRIPLE]
 for i,j,z in s['bindungen']:mol.AddBond(i,j,formen[z])
 mol.AddConformer(form,assignId=True)
 k=mol.GetMol()
 Chem.SanitizeMol(k)
 Chem.AssignStereochemistryFrom3D(k,confId=0,replaceExistingTags=True)
 return {'formel':rdMolDescriptors.CalcMolFormula(k),'inchiKey':Chem.MolToInchiKey(k)}
def pruefen(stoff,formel,inchi):
 fordere(type(formel)==str and re.fullmatch('(?:[A-Z][a-z]?[0-9]{0,3}){1,6}',formel),'Summenformel ohne Leerzeichen angeben.')
 fordere(type(inchi)==str and re.fullmatch('[A-Z]{14}-[A-Z]{10}-[A-Z]',inchi),'InChIKey der unabhängigen Quelle angeben.')
 fach=kennung(stoff)
 fordere(fach['formel']==formel,'Die Summenformel weicht vom Beleg ab.')
 fordere(fach['inchiKey']==inchi,'Bindungen, Stereochemie und gewählte chemische Form prüfen.')
 return fach
