"""Vergleicht zwei geprüfte PubChem-Modelle. Nur einfache zentrale und E/Z-Stereochemie."""
from pubchem import lesen
from stoffcheck import abgleich
from messband import fordere

def _signaturen(m):
    from rdkit import Chem
    fordere(m.GetNumAtoms()<=128,'Nur kleine Vergleichsmoleküle.')
    v=Chem.RemoveHs(Chem.Mol(m))
    def schluessel(a):return Chem.MolToSmiles(a,canonical=True,isomericSmiles=True)
    for atom in v.GetAtoms():
        fordere(not atom.GetIsotope()and not atom.GetAtomMapNum() and atom.GetFormalCharge()==0 and atom.GetNumRadicalElectrons()==0,'Nur neutrale, unmarkierte Vergleichsmoleküle.')
    # Eine Biarylachse kann zusätzliche Stereochemie mitbringen.
    for b in v.GetBonds():
        fordere(b.IsInRing() or not (b.GetBeginAtom().GetIsAromatic() and b.GetEndAtom().GetIsAromatic()),'Biarylachse gesondert beurteilen.')
    z=[];d=[]
    for a in Chem.FindPotentialStereo(v,cleanIt=False,flagPossible=True):
        fordere(a.specified==Chem.StereoSpecified.Specified,'Stereochemie fehlt oder ist unbestimmt.')
        i=a.centeredOn
        if a.type==Chem.StereoType.Atom_Tetrahedral:
            atom=v.GetAtomWithIdx(i)
            fordere(atom.GetAtomicNum()==6 and not atom.IsInRing() and atom.GetChiralTag() in (Chem.ChiralType.CHI_TETRAHEDRAL_CW,Chem.ChiralType.CHI_TETRAHEDRAL_CCW),'Nur tetraedrische C-Zentren außerhalb von Ringen.')
            z.append(i)
        elif a.type==Chem.StereoType.Bond_Double:
            b=v.GetBondWithIdx(i)
            fordere(not b.IsInRing() and all(u.GetAtomicNum()==6 and sum(w.GetBondTypeAsDouble()==2 for w in u.GetBonds())==1 for u in (b.GetBeginAtom(),b.GetEndAtom())),'Nur isolierte oder konjugierte C=C außerhalb von Ringen.')
            d.append(i)
        else:raise ValueError('Anderes Stereoelement gesondert beurteilen.')
    fordere(len(z)+len(d)<=8,'Höchstens acht Stereoelemente.')
    for b in v.GetBonds():
        if b.GetBondTypeAsDouble()==2:
            fordere(not any(sum(w.GetBondTypeAsDouble()==2 for w in u.GetBonds())>1 for u in (b.GetBeginAtom(),b.GetEndAtom())),'Kumulierte Doppelbindungen gesondert prüfen.')
    spiegel=Chem.Mol(v)
    for i in z:fordere(spiegel.GetAtomWithIdx(i).InvertChirality(),'Inversion des Stereozentrums war nicht möglich.')
    Chem.AssignStereochemistry(spiegel,cleanIt=True,force=True)
    return dict(graph=Chem.MolToSmiles(v,canonical=True,isomericSmiles=False),form=schluessel(v),spiegel=schluessel(spiegel),zentren=len(z),doppel=len(d))

def _relation(a,b):
    if a['graph']!=b['graph']:return 'Konstitutionsisomere'
    if a['form']==b['form']:return 'gleiche Konfiguration'
    if a['spiegel']==b['form'] and b['spiegel']==a['form']:return 'Enantiomere'
    return 'Diastereomere'

def _profil(angaben):
    fordere(type(angaben)==dict and set(angaben)=={'sdf','eigenschaften','cid','sdf_sha256','json_sha256'},'Je Stoff zwei Quellen, CID und beide Prüfsummen angeben.')
    r=abgleich(**angaben)
    q=lesen(angaben['sdf'],cid=r['cid'],sha256=r['sdf_sha256'],formel=r['formel'])
    from rdkit import Chem
    # Nur die schon geprüften Zeilen des V2000-Bindungsblocks übernehmen.
    block='\n'.join(angaben['sdf'].decode('ascii').splitlines()[:5+len(q['atome'])+len(q['bindungen'])])+'\n'
    m=Chem.MolFromMolBlock(block,sanitize=True,removeHs=False,strictParsing=True)
    Chem.RemoveStereochemistry(m)
    Chem.AssignStereochemistryFrom3D(m,confId=0,replaceExistingTags=True)
    s=_signaturen(m)
    return s,dict(r,zentren=s['zentren'],doppel=s['doppel'],selbstspiegel=s['form']==s['spiegel'])

def vergleich(links,rechts):
    """Prüft die Summenformel und vergleicht Bindungsgraph, räumliche Konfiguration und Spiegelbild."""
    a,r=_profil(links);b,s=_profil(rechts)
    fordere(r['formel']==s['formel'],'Die Summenformeln unterscheiden sich.')
    art=_relation(a,b)
    fordere(art==_relation(b,a),'Richtungsabhängiger Vergleich.')
    return dict(art=art,links=r,rechts=s)
