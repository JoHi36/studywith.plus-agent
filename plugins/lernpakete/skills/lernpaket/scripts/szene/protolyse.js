// Ein konjugiertes Paar im ideal verdünnten Wasser. Alle Konzentrationen nach dem Mischen in mol/L.
function protolyse(pKs,saeure,base,hcl=0,naoh=0,pKw=14){
 const c=Number.isFinite(saeure)&&Number.isFinite(base)?saeure+base:NaN;
 if(![saeure,base,hcl,naoh].every(v=>Number.isFinite(v)&&v>=0&&v<=1)||
   !Number.isFinite(pKw)||pKw<11||pKw>16||
   (c>0?(!Number.isFinite(pKs)||pKs<0||pKs>16):pKs!==null))
  throw new RangeError('Konzentration oder Säurekonstante außerhalb des Modells');
 const ks=c>0?pKs:0,z=naoh-hcl;
 // Ladungsdifferenz in mol/L. Monoton fallend mit dem pH, auch am Äquivalenzpunkt.
 function bilanz(p){
  const netto=p<=ks?(z+base)-c/(1+Math.pow(10,ks-p)):(z-saeure)+c/(1+Math.pow(10,p-ks));
  return Math.pow(10,-p)-Math.pow(10,p-pKw)+netto
 }
 let l=-2,r=pKw+2;
 for(let i=0;i<57;i++){
  const m=(l+r)/2,b=bilanz(m);
  if(b===0){l=m;r=m;break}
  if(b>0)l=m;else r=m
 }
 const ph=(l+r)/2,h=Math.pow(10,-ph),oh=Math.pow(10,ph-pKw);
 const a=c/(1+Math.pow(10,ks-ph)),ha=c/(1+Math.pow(10,ph-ks));
 const beta=Math.LN10*(h+oh+(c===0?0:ha*a/c));
 return {ph,poh:pKw-ph,h,oh,ha,a,beta}
}
// Volumina in mL, Konzentrationen in mol/L. Vorzeichen + für NaOH, − für HCl.
function titrierpunkt(pKs,saeure,base,hcl,naoh,ml,zugabe,staerke,pKw=14){
 if(![ml,zugabe,staerke].every(Number.isFinite)||ml<.001||ml>1e5||Math.abs(zugabe)>1e5||staerke<=0||staerke>1||
   ![saeure,base,hcl,naoh].every(v=>Number.isFinite(v)&&v>=0&&v<=1))
  throw new RangeError('Mischung außerhalb des Modells');
 const gesamt=ml+Math.abs(zugabe),f=ml/gesamt,g=staerke*Math.abs(zugabe)/gesamt;
 return protolyse(pKs,saeure*f,base*f,hcl*f+(zugabe<0?g:0),naoh*f+(zugabe>0?g:0),pKw)
}
