// Nur Zahlen. In Koordinaten und Flächen steht ab dem zweiten Tripel der Abstand zum vorigen.
function netzdaten(teile){
 let punkte=0,dreiecke=0;
 const nein=()=>{throw Error('Ungültige Modellgeometrie')};
 if(!Array.isArray(teile)||teile.length<2||teile.length>28)nein();
 function lese(z,lo,hi,differenz){
  const aus=[];
  for(let i=0;i<z.length;i++){
   if(!Number.isInteger(z[i]))nein();
   const v=z[i]+(differenz&&i>=3?aus[i-3]:0);
   if(v<lo||v>hi)nein();
   aus.push(v)
  }
  return aus
 }
 return teile.map(teil=>{
  if(!Array.isArray(teil)||teil.length!==3||!teil.every(Array.isArray))nein();
  const [a,b,c]=teil;
  if(a.length<9||a.length%3||a.length!==b.length||!c.length||c.length%3)nein();
  punkte+=a.length/3;dreiecke+=c.length/3;
  if(punkte>8300||dreiecke>13700)nein();
  const v=lese(a,-16500,16500,true),n=lese(b,-128,127,false),f=lese(c,0,a.length/3-1,true);
  for(let i=0;i<n.length;i+=3){
   const q=n[i]**2+n[i+1]**2+n[i+2]**2;
   if(q<112**2||q>129**2)nein()
  }
  for(let i=0;i<f.length;i+=3)if(f[i]===f[i+1]||f[i]===f[i+2]||f[i+1]===f[i+2])nein();
  return [v,n,f]
 })
}
