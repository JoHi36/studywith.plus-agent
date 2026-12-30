// Nur sichtbare Pixel der ausgewählten Teile hervorheben. Der Treffertest bleibt unverändert.
if(aktiv&&ids){
 const zurGruppe=cfg.teile.map(g=>g[0]===aktiv),breite=max(1,round(W/240)),rand=breite+1;
 const farbe=plus.open?good:azure,licht=mix(white,farbe,.15),schatten=mix(black,farbe,.14);
 const inKanaele=f=>[1,3,5].map(i=>parseInt(f.slice(i,i+2),16)),hell=inKanaele(licht),dunkel=inKanaele(schatten);
 for(let y=rand;y<H-rand;y++)for(let x=rand;x<W-rand;x++){
  const k=W*y+x;if(!zurGruppe[ids[k]-1]||img[4*k+3]<45)continue;
  let d=1;
  for(;d<=rand;d++)if(!zurGruppe[ids[k-d]-1]||!zurGruppe[ids[k+d]-1]||!zurGruppe[ids[k-W*d]-1]||!zurGruppe[ids[k+W*d]-1])break;
  if(d>rand)continue;
  const ton=d<=breite?hell:dunkel,a=d<=breite?.92:.69;
  for(let j=0;j<3;j++)img[4*k+j]=round(lerp(img[4*k+j],ton[j],a))
 }
}
