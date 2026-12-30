// Äquivalente Nachbarn mit Spin 1/2, gemeinsames J. Das Integral wird in Hz gebildet.
function nmrGruppe(ppm,mhz,anzahl,nachbarn,jHz,breiteHz){
 if(![ppm,mhz,anzahl,nachbarn,jHz,breiteHz].every(Number.isFinite)||
    Math.abs(ppm)>1e4||mhz<1||mhz>1e4||!Number.isInteger(anzahl)||anzahl<1||anzahl>1e4||
    !Number.isInteger(nachbarn)||nachbarn<0||nachbarn>12||jHz<0||jHz>1e4||
    (nachbarn===0?jHz!==0:jHz<.001)||breiteHz<.001||breiteHz>1e4)
    throw new RangeError('Ungültige Parameter der Signalgruppe');
 const linien=[],mitte=ppm*mhz,r=breiteHz/2;
 let gewicht=1;
 for(let i=0;i<=nachbarn;i++){
  const hz=mitte+(i-nachbarn/2)*jHz;
  const flaeche=anzahl*gewicht/Math.pow(2,nachbarn);
  linien.push({hz,ppm:hz/mhz,flaeche});
  gewicht=gewicht*(nachbarn-i)/(i+1)
 }
 function beiHz(hz){
  if(!Number.isFinite(hz)||Math.abs(hz)>2e8)throw new RangeError('Abszisse in Hz prüfen');
  let summe=0;
  for(let l of linien)summe+=l.flaeche*r/(Math.PI*(r*r+(hz-l.hz)*(hz-l.hz)));
  return summe
 }
 return {linien,mitte,beiHz}
}
// Positives Signal des reinen Lösungsmittels nach Dunkelabzug. Ideal, keine Streuung.
function photometrie(probe,blind,dunkel=0){
 if(![probe,blind,dunkel].every(Number.isFinite)||dunkel<0||blind<=dunkel||probe<=dunkel||probe>blind)
  throw new RangeError('Lichtsignal außerhalb des idealen Messbereichs');
 const t=(probe-dunkel)/(blind-dunkel);
 if(!(t>0&&t<=1))throw new RangeError('Transmission außerhalb des darstellbaren Bereichs');
 return {t,extinktion:t===1?0:-Math.log10(t)}
}
function lambertBeer(epsilonLiterMolCm,cMolLiter,wegCm){
 if(![epsilonLiterMolCm,cMolLiter,wegCm].every(Number.isFinite)||
   epsilonLiterMolCm<0||cMolLiter<0||wegCm<0)throw new RangeError('Absorptionsdaten prüfen');
 const extinktion=epsilonLiterMolCm*cMolLiter*wegCm;
 if(!Number.isFinite(extinktion)||extinktion>300||extinktion<0||
   (extinktion===0&&epsilonLiterMolCm>0&&cMolLiter>0&&wegCm>0))
   throw new RangeError('Extinktion außerhalb des darstellbaren Bereichs');
 return {t:Math.pow(10,-extinktion),extinktion}
}
