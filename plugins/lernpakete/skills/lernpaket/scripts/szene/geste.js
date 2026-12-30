// Antippen und Ziehen auf derselben Zeichenfläche. Der Grenzwert zählt CSS-Pixel.
function tippUndZug(treffer,ziehen,tippen,ende=null,schwelle=6){
 if(!Number.isFinite(schwelle)||schwelle<1||schwelle>18)throw Error('Ungültige Bewegungsschwelle');
 interact((x,y)=>{
  const ort=treffer(x,y);
  return ort===false?false:{ort,bewegt:false,faktor:scale}
 },(x,y,p)=>{
  const a=p.k;
  if(!a.bewegt&&hypot(x-p.x,y-p.y)*a.faktor>schwelle)a.bewegt=true;
  if(a.bewegt)ziehen(a.ort,x-p.x,y-p.y,x,y)
 },p=>{
  const a=p.k;
  if(!p.abbruch&&!a.bewegt)tippen(a.ort,p.x,p.y);
  if(ende)ende(a.ort,a.bewegt,p.abbruch)
 },true)
}
