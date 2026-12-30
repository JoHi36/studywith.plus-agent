// E für die angegebene Reaktionsrichtung. Aktivitäten und Q sind dimensionslos. Logarithmen zur Basis zehn.
function nernstE(standardV,kelvin,n,lgQ){
 if(![standardV,kelvin,n,lgQ].every(Number.isFinite)||Math.abs(standardV)>12||
   kelvin<200||kelvin>500||!Number.isInteger(n)||n<1||n>100||
   Math.abs(lgQ)>500)throw new RangeError('Ungültige Eingabe für die Nernst-Gleichung');
 const R=8.31446261815324,F=96485.33212331;
 const dekade=R*kelvin*Math.LN10/(n*F);
 const volt=standardV-dekade*lgQ;
 return {volt,dekade,deltaG:-n*F*volt,lgK:standardV/dekade}
}
// Ox + m H⁺ + n e⁻ ⇌ Red. Protonen im Produkt als negative Zahl. eta=0 für E°, eta=7 für ein E°′ bei pH 7.
function redoxpaarE(standardV,kelvin,n,lgOx,lgRed,m=0,ph=0,eta=0){
 if(![lgOx,lgRed,m,ph,eta].every(Number.isFinite)||Math.abs(lgOx)>120||Math.abs(lgRed)>120||
    !Number.isInteger(m)||Math.abs(m)>24||ph< -2||ph>16||eta< -2||eta>16)
  throw new RangeError('Ungültige Eingabe für das Redoxpaar');
 const q=nernstE(standardV,kelvin,n,lgRed-lgOx+m*(ph-eta));
 return {volt:q.volt,dekade:q.dekade,proPH:-m*q.dekade}
}
