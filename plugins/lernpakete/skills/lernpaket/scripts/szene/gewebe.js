// Materialrampen für Schnitt und räumliche Ansicht. Erst nach der Farbübernahme aus dem Player bilden.
function gewebeton(f){
 let speicher=[],schema=null;
 return function(t){if(schema!==tones){speicher=[];schema=tones}
  const j=round(clamp(t)*100);if(speicher[j])return speicher[j];
  const [grund,mittel,hell]=f();
  return speicher[j]=j<58?mix(grund,mittel,j/58):mix(mittel,hell,(j-58)/42)}
}
const elfenbein=gewebeton(()=>[mix(black,wine,.13),mix(gold,wine,.35),mix(gold,white,.82)]);
const muskelfarbe=gewebeton(()=>[mix(black,wine,.29),mix(wine,orange,.42),mix(orange,white,.7)]);
const sehnenfarbe=gewebeton(()=>[mix(black,petrol,.24),mix(petrol,white,.22),mix(petrol,white,.86)]);
